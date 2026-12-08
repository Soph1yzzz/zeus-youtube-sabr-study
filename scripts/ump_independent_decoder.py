#!/usr/bin/env python3
"""Independent UMP (application/vnd.yt-ump) & raw Protobuf wire-level decoder.

Implements the modified RFC8794 prefix-coded varint framing documented in
gsuberland/UMP_Format and cross-checks part IDs against LuanRT/googlevideo,
SmartTube (#6281), Brave Browser (#55384, #59929, #56550), and HelpFreedom/youthub.

Strict epistemic boundary:
- Unknown protobuf fields are preserved by wire field number and wire type
  without inventing unverified field names.
- The 37-byte trailing bytes in Part 57 value.field_2 are reported strictly as
  structural observations (1-byte version 0x01 + 4-byte constant prefix
  d1dfcc96 + 32-byte high-entropy opaque block), never as cryptographically
  verified HMAC/signatures without the server secret key.
"""

from __future__ import annotations

import argparse
import base64
import json
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

# Known UMP Part IDs grounded in LuanRT/googlevideo, gsuberland/UMP_Format,
# Brave #55384/#59929/#56550, SmartTube #6281, and HelpFreedom/youthub.
KNOWN_UMP_PART_IDS: dict[int, str] = {
    10: "ONESIE_HEADER",
    11: "ONESIE_DATA",
    12: "ONESIE_ENCRYPTED_MEDIA",
    20: "MEDIA_HEADER",
    21: "MEDIA",
    22: "MEDIA_END",
    31: "LIVE_METADATA",
    33: "LIVE_METADATA_PROMISE",
    34: "LIVE_METADATA_PROMISE_CANCELLATION",
    35: "NEXT_REQUEST_POLICY",
    36: "USTREAMER_VIDEO_AND_FORMAT_DATA",
    37: "FORMAT_SELECTION_CONFIG",
    38: "USTREAMER_SELECTED_MEDIA_STREAM",
    42: "FORMAT_INITIALIZATION_METADATA",
    43: "SABR_REDIRECT",
    44: "SABR_ERROR",
    45: "SABR_SEEK",
    46: "RELOAD_PLAYER_RESPONSE",
    47: "PLAYBACK_START_POLICY",
    48: "ALLOWED_CACHED_FORMATS",
    49: "START_BW_SAMPLING_HINT",
    50: "PAUSE_BW_SAMPLING_HINT",
    51: "SELECTABLE_FORMATS",
    52: "REQUEST_IDENTIFIER",
    53: "REQUEST_CANCELLATION_POLICY",
    54: "ONESIE_PREFETCH_REJECTION",
    55: "TIMELINE_CONTEXT",
    56: "REQUEST_PIPELINING",
    57: "SABR_CONTEXT_UPDATE",
    58: "STREAM_PROTECTION_STATUS",
    59: "SABR_CONTEXT_SENDING_POLICY",
    60: "LAWNMOWER_POLICY",
    61: "SABR_ACK",
    62: "END_OF_TRACK",
    63: "CACHE_LOAD_POLICY",
    64: "LAWNMOWER_MESSAGING_POLICY",
    65: "PREWARM_CONNECTION",
    67: "SNACKBAR_MESSAGE",
}

# SabrContextScope enum aligned with SmartTube (#6281) & Brave (#56550):
# scope=4 corresponds to SABR_CONTEXT_SCOPE_CONTENT_ADS.
SABR_CONTEXT_SCOPE_MAP: dict[int, str] = {
    0: "UNKNOWN",
    1: "PLAYBACK",
    2: "REQUEST",
    3: "WATCH_ENDPOINT",
    4: "CONTENT_ADS",
}


def read_ump_varint(buf: bytes, pos: int) -> tuple[int, int]:
    """Decode one UMP modified-RFC8794 varint (1..5 bytes)."""
    if pos >= len(buf):
        raise ValueError(f"Unexpected EOF reading UMP varint at offset {pos}")
    prefix = buf[pos]
    pos += 1
    size = 0
    for shift in range(1, 6):
        if (prefix & (128 >> (shift - 1))) == 0:
            size = shift
            break
    if size == 0:
        raise ValueError(f"Invalid UMP varint prefix 0x{prefix:02x} at offset {pos - 1}")
    if size == 1:
        return prefix, pos
    needed = size - 1
    if pos + needed > len(buf):
        raise ValueError(
            f"Truncated {size}-byte UMP varint at offset {pos - 1} (remaining={len(buf) - pos})"
        )
    if size == 2:
        val = (buf[pos] << 6) | (prefix & 0b0011_1111)
        return val, pos + 1
    if size == 3:
        val = ((buf[pos] | (buf[pos + 1] << 8)) << 5) | (prefix & 0b0001_1111)
        return val, pos + 2
    if size == 4:
        val = (
            (buf[pos] | (buf[pos + 1] << 8) | (buf[pos + 2] << 16)) << 4
        ) | (prefix & 0b0000_1111)
        return val, pos + 3
    # size == 5: ignore lower 3 bits of prefix, read 32-bit little-endian integer.
    val = (
        buf[pos]
        | (buf[pos + 1] << 8)
        | (buf[pos + 2] << 16)
        | (buf[pos + 3] << 24)
    )
    return val, pos + 4


def encode_ump_varint(value: int) -> bytes:
    """Encode an unsigned integer into UMP modified-RFC8794 varint bytes."""
    if value < 0 or value > 0xFFFF_FFFF:
        raise ValueError(f"UMP varint out of 32-bit unsigned range: {value}")
    if value < 128:
        return bytes([value])
    if value < (1 << 14):
        return bytes([0x80 | (value & 0x3F), (value >> 6) & 0xFF])
    if value < (1 << 21):
        rem = value >> 5
        return bytes([0xC0 | (value & 0x1F), rem & 0xFF, (rem >> 8) & 0xFF])
    if value < (1 << 28):
        rem = value >> 4
        return bytes(
            [
                0xE0 | (value & 0x0F),
                rem & 0xFF,
                (rem >> 8) & 0xFF,
                (rem >> 16) & 0xFF,
            ]
        )
    return bytes(
        [
            0xF0,
            value & 0xFF,
            (value >> 8) & 0xFF,
            (value >> 16) & 0xFF,
            (value >> 24) & 0xFF,
        ]
    )


def _read_pb_varint(data: bytes, pos: int) -> tuple[int, int]:
    result = 0
    shift = 0
    while pos < len(data):
        b = data[pos]
        pos += 1
        result |= (b & 0x7F) << shift
        if (b & 0x80) == 0:
            return result, pos
        shift += 7
        if shift > 63:
            raise ValueError("Protobuf varint overflow")
    raise ValueError("Truncated protobuf varint")


def _try_ascii(raw: bytes) -> str | None:
    if not raw:
        return None
    if all(32 <= b <= 126 for b in raw):
        return raw.decode("ascii")
    return None


def decode_protobuf_raw(data: bytes, max_depth: int = 3) -> list[dict[str, Any]]:
    """Decode raw Protobuf wire fields without inventing unknown field names."""
    fields: list[dict[str, Any]] = []
    pos = 0
    while pos < len(data):
        tag, pos = _read_pb_varint(data, pos)
        field_num = tag >> 3
        wire_type = tag & 0x07
        if field_num == 0:
            raise ValueError("Invalid protobuf field number 0")
        if wire_type == 0:  # varint
            val, pos = _read_pb_varint(data, pos)
            fields.append({"field": field_num, "wire_type": "varint", "value": val})
        elif wire_type == 1:  # 64-bit
            if pos + 8 > len(data):
                raise ValueError("Truncated 64-bit protobuf field")
            raw = data[pos : pos + 8]
            pos += 8
            fields.append(
                {
                    "field": field_num,
                    "wire_type": "fixed64",
                    "value": int.from_bytes(raw, "little"),
                }
            )
        elif wire_type == 2:  # length-delimited
            length, pos = _read_pb_varint(data, pos)
            if pos + length > len(data):
                raise ValueError("Truncated length-delimited protobuf field")
            raw = data[pos : pos + length]
            pos += length
            entry: dict[str, Any] = {
                "field": field_num,
                "wire_type": "bytes",
                "length": length,
                "hex": raw.hex(),
            }
            ascii_val = _try_ascii(raw)
            if ascii_val is not None:
                entry["ascii"] = ascii_val
            if max_depth > 0 and length > 0 and ascii_val is None:
                try:
                    nested = decode_protobuf_raw(raw, max_depth=max_depth - 1)
                    if nested:
                        entry["nested_fields"] = nested
                except ValueError:
                    pass
            fields.append(entry)
        elif wire_type == 5:  # 32-bit
            if pos + 4 > len(data):
                raise ValueError("Truncated 32-bit protobuf field")
            raw = data[pos : pos + 4]
            pos += 4
            fields.append(
                {
                    "field": field_num,
                    "wire_type": "fixed32",
                    "value": int.from_bytes(raw, "little"),
                }
            )
        else:
            raise ValueError(f"Unsupported protobuf wire type {wire_type}")
    return fields


def decode_params_token(token: str) -> dict[str, Any]:
    """Decode a base64/base64url YouTube playerRequest.params protobuf token."""
    cleaned = token.strip()
    padded = cleaned + ("=" * ((4 - len(cleaned) % 4) % 4))
    raw = base64.urlsafe_b64decode(padded)
    return {
        "token": cleaned,
        "length_bytes": len(raw),
        "hex": raw.hex(),
        "protobuf_fields": decode_protobuf_raw(raw, max_depth=3),
    }


@dataclass
class UmpPart:
    part_id: int
    name: str
    offset: int
    length: int
    truncated: bool
    payload_hex_preview: str
    decoded_fields: list[dict[str, Any]] | None
    known_annotations: dict[str, Any]


def annotate_known_part(part_id: int, fields: list[dict[str, Any]] | None) -> dict[str, Any]:
    """Attach strictly verified protocol annotations for well-known control parts."""
    if not fields:
        return {}
    out: dict[str, Any] = {}
    if part_id == 35:  # NEXT_REQUEST_POLICY
        for f in fields:
            if f["field"] == 4 and f["wire_type"] == "varint":
                out["backoff_time_ms"] = f["value"]
            elif f["field"] == 1 and f["wire_type"] == "varint":
                out["target_audio_readahead_ms"] = f["value"]
            elif f["field"] == 2 and f["wire_type"] == "varint":
                out["target_video_readahead_ms"] = f["value"]
    elif part_id == 57:  # SABR_CONTEXT_UPDATE
        for f in fields:
            if f["field"] == 1 and f["wire_type"] == "varint":
                out["context_type"] = f["value"]
            elif f["field"] == 2 and f["wire_type"] == "varint":
                out["scope_raw"] = f["value"]
                if f["value"] in SABR_CONTEXT_SCOPE_MAP:
                    out["scope_name"] = SABR_CONTEXT_SCOPE_MAP[f["value"]]
            elif f["field"] == 3 and f["wire_type"] == "bytes" and "nested_fields" in f:
                inner = f["nested_fields"]
                for sub in inner:
                    if sub["field"] == 1 and sub["wire_type"] == "bytes" and "nested_fields" in sub:
                        meta: dict[str, Any] = {}
                        for m in sub["nested_fields"]:
                            if m["field"] == 1 and m["wire_type"] == "varint":
                                meta["timestamp_ms"] = m["value"]
                            elif m["field"] == 2 and m["wire_type"] == "varint":
                                meta["duration_ms"] = m["value"]
                            elif m["field"] == 3 and m["wire_type"] == "bytes" and "nested_fields" in m:
                                for e in m["nested_fields"]:
                                    if e["field"] == 1 and "ascii" in e:
                                        meta["event_id_ascii"] = e["ascii"]
                        if meta:
                            out["context_payload_fields"] = meta
                    elif sub["field"] == 2 and sub["wire_type"] == "bytes" and sub["length"] == 37:
                        hx = sub["hex"]
                        out["trailing_37b_block_structural"] = {
                            "total_bytes": 37,
                            "leading_byte_hex": hx[:2],
                            "next_4_bytes_hex": hx[2:10],
                            "remaining_32_bytes_hex": hx[10:],
                            "cryptographic_status": "unverified_opaque_block_structural_observation_only",
                        }
            elif f["field"] == 4 and f["wire_type"] == "varint":
                out["send_by_default"] = bool(f["value"])
            elif f["field"] == 5 and f["wire_type"] == "varint":
                out["write_policy"] = f["value"]
    elif part_id == 67:  # SNACKBAR_MESSAGE
        for f in fields:
            if f["field"] == 1 and f["wire_type"] == "varint":
                out["message_id_varint"] = f["value"]
    return out


def parse_ump(buf: bytes) -> dict[str, Any]:
    """Parse a complete or partial UMP response buffer."""
    parts: list[UmpPart] = []
    pos = 0
    while pos < len(buf):
        start = pos
        part_id, pos = read_ump_varint(buf, pos)
        length, pos = read_ump_varint(buf, pos)
        available = len(buf) - pos
        truncated = length > available
        payload = buf[pos : pos + min(length, available)]
        pos += len(payload)
        name = KNOWN_UMP_PART_IDS.get(part_id, f"UNKNOWN_{part_id}")
        decoded_fields = None
        if not truncated and part_id not in (21, 22) and length > 0:
            try:
                decoded_fields = decode_protobuf_raw(payload, max_depth=3)
            except ValueError:
                decoded_fields = None
        annotations = annotate_known_part(part_id, decoded_fields)
        parts.append(
            UmpPart(
                part_id=part_id,
                name=name,
                offset=start,
                length=length,
                truncated=truncated,
                payload_hex_preview=payload[:32].hex(),
                decoded_fields=decoded_fields,
                known_annotations=annotations,
            )
        )
        if truncated:
            break

    part_ids = [p.part_id for p in parts]
    has_media = any(pid in (20, 21) for pid in part_ids)
    backoff_values = [
        p.known_annotations["backoff_time_ms"]
        for p in parts
        if p.part_id == 35 and "backoff_time_ms" in p.known_annotations
    ]
    if has_media:
        state = "RELEASED_MEDIA"
    elif 57 in part_ids and 35 in part_ids and backoff_values:
        state = "GATED_BACKOFF"
    else:
        state = "CONTROL_ONLY"

    return {
        "total_bytes": len(buf),
        "part_count": len(parts),
        "state_classification": state,
        "has_media": has_media,
        "backoff_time_ms": backoff_values[0] if backoff_values else None,
        "parts": [asdict(p) for p in parts],
    }


def _pb_varint(v: int) -> bytes:
    out = bytearray()
    while True:
        b = v & 0x7F
        v >>= 7
        if v:
            out.append(b | 0x80)
        else:
            out.append(b)
            return bytes(out)


def _self_test() -> None:
    """Verify 105B/104B framing, scope=4 CONTENT_ADS mapping, and real Exp 11 capture."""
    # 1. Real captured 105-byte UMP packet from Exp 11 Trial 1 (backoff=4000ms)
    real_105_hex = (
        "395c080510041a520a2708d083a5afa53410a01f1a1b0a17"
        "6a676f5961374b714c4e3664766341507537537034417310"
        "01122501d1dfcc96f98a391fa78975fff9e45b2f747e2c7f"
        "e9ecf3aab93a6ccefc898d19dc2c57522802200128024302"
        "0801230520a01f3a00"
    )
    real_105 = bytes.fromhex(real_105_hex)
    assert len(real_105) == 105, f"Expected 105B, got {len(real_105)}"
    parsed_105 = parse_ump(real_105)
    assert parsed_105["state_classification"] == "GATED_BACKOFF"
    assert parsed_105["backoff_time_ms"] == 4000
    assert [p["part_id"] for p in parsed_105["parts"]] == [57, 67, 35]
    p57_ann = parsed_105["parts"][0]["known_annotations"]
    assert p57_ann["context_type"] == 5
    assert p57_ann["scope_raw"] == 4
    assert p57_ann["scope_name"] == "CONTENT_ADS"
    assert p57_ann["send_by_default"] is True
    assert p57_ann["write_policy"] == 2
    assert p57_ann["context_payload_fields"]["duration_ms"] == 4000
    assert p57_ann["trailing_37b_block_structural"]["next_4_bytes_hex"] == "d1dfcc96"
    assert parsed_105["parts"][1]["name"] == "SNACKBAR_MESSAGE"
    assert parsed_105["parts"][1]["known_annotations"]["message_id_varint"] == 1

    # 2. Synthetic 104B packet when backoff_time_ms shrinks to 1-byte varint (< 128ms)
    p57_payload = bytes([0x08, 0x05, 0x10, 0x04, 0x1A, 86]) + bytes(86)
    p67_payload = bytes([0x08, 0x01])
    p35_100 = bytes([0x20]) + _pb_varint(100) + bytes([0x3A, 0x00])
    pkt_104 = (
        encode_ump_varint(57) + encode_ump_varint(len(p57_payload)) + p57_payload
        + encode_ump_varint(67) + encode_ump_varint(len(p67_payload)) + p67_payload
        + encode_ump_varint(35) + encode_ump_varint(len(p35_100)) + p35_100
    )
    assert len(pkt_104) == 104, f"Expected 104B, got {len(pkt_104)}"
    parsed_104 = parse_ump(pkt_104)
    assert parsed_104["backoff_time_ms"] == 100

    # 3. Params decoding verification
    eafg = decode_params_token("eAFgAQ")
    assert eafg["hex"] == "78016001"
    assert [(f["field"], f["value"]) for f in eafg["protobuf_fields"]] == [(15, 1), (12, 1)]

    print(
        json.dumps(
            {
                "self_test": "PASS",
                "real_105b_exp11_t1": parsed_105,
                "pkt_104_bytes": len(pkt_104),
                "eafg_params": eafg,
            },
            indent=2,
        )
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Independent UMP/SABR & protobuf params wire-level decoder")
    parser.add_argument("--self-test", action="store_true", help="Run built-in 105B/104B/params verification tests")
    parser.add_argument("--decode-params", nargs="+", metavar="TOKEN", help="Decode one or more base64 playerRequest.params tokens")
    parser.add_argument("--hex", help="Hex-encoded UMP payload")
    parser.add_argument("--b64", help="Base64-encoded UMP payload")
    parser.add_argument("--file", type=Path, help="Raw binary UMP payload file")
    args = parser.parse_args()

    if args.self_test:
        _self_test()
        return 0
    if args.decode_params:
        decoded = [decode_params_token(tok) for tok in args.decode_params]
        print(json.dumps(decoded, indent=2))
        return 0
    if args.hex:
        raw = bytes.fromhex(args.hex.strip())
    elif args.b64:
        raw = base64.b64decode(args.b64.strip())
    elif args.file:
        raw = args.file.read_bytes()
    else:
        raw = sys.stdin.buffer.read()
    print(json.dumps(parse_ump(raw), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
