"""Serialise lake-zonemap entries to the 48-byte wire layout and print the golden vectors."""
import math, struct
from zonemap_ref import build, INT64, FLOAT64, BYTES16


def entry_bytes(field_id, e):
    """e is the dict returned by zonemap_ref.build(); returns the 48-byte entry."""
    flags = ((e["HAS_NULLS"] << 0) | (e["ALL_NULLS"] << 1) | (e["HAS_NAN"] << 2) | (e["ALL_NAN"] << 3)
             | (e["MIN_TRUNC"] << 4) | (e["MAX_TRUNC"] << 5))

    def slot(v):
        if v is None:
            return bytes(16)
        if e["ptype"] == BYTES16:
            return v
        if e["ptype"] == FLOAT64:
            return struct.pack("<d", v) + bytes(8)
        return struct.pack("<q", v) + bytes(8)
    b = struct.pack("<IBBHII", field_id, e["ptype"], flags, 0, e["row_count"], e["null_count"]) + slot(e["min"]) + slot(e["max"])
    assert len(b) == 48
    return b


if __name__ == "__main__":
    print("INT64 field 7 [5, -3, null, 9]:", entry_bytes(7, build(INT64, [5, -3, None, 9])).hex())
    print("FLOAT64 field 2 [0.0, -0.0, NaN, 1.5]:", entry_bytes(2, build(FLOAT64, [0.0, -0.0, math.nan, 1.5])).hex())
    print("BYTES16 field 3 ['apple', 'zebra-crossing-stripes']:",
          entry_bytes(3, build(BYTES16, [b"apple", b"zebra-crossing-stripes"])).hex())
    print("INT64 field 4, three null rows:", entry_bytes(4, build(INT64, [None, None, None])).hex())
