#!/usr/bin/env python3
"""
SillyTavern Character Card PNG Extractor

Extracts JSON data from SillyTavern character card PNG files.
SillyTavern stores the character JSON in the PNG's tEXt chunk with
keyword 'chara' (V2 legacy format) or 'ccv3' (V3 format), encoded as base64.

Usage:
    python extract_card.py <path_to_png>          # Extract single PNG
    python extract_card.py <path_to_dir>          # Extract all PNGs in directory
    python extract_card.py <path_to_png> --dump   # Dump to stdout instead of file
    python extract_card.py <path_to_png> -o out.json  # Specify output path

Output: Saves <original_name>.json next to the PNG (or in current dir with -o).
"""

import struct
import json
import base64
import os
import sys
import argparse


def read_png_chunks(path):
    """Read PNG file and yield (chunk_type, chunk_data) for all chunks."""
    with open(path, 'rb') as f:
        # Validate PNG signature
        sig = f.read(8)
        if sig != b'\x89PNG\r\n\x1a\n':
            raise ValueError(f"Not a valid PNG file: {path}")

        while True:
            header = f.read(8)
            if not header or len(header) < 8:
                break  # End of file
            chunk_len = struct.unpack('>I', header[:4])[0]
            chunk_type = header[4:8]  # type is already in the header!
            chunk_data = f.read(chunk_len)
            f.read(4)  # CRC (skip)
            yield chunk_type.decode('ascii', errors='replace'), chunk_data
            if chunk_type == b'IEND':
                break


def extract_json_from_png(path):
    """
    Extract character JSON from a SillyTavern PNG card.
    
    Returns (json_data, keyword, source) where:
        json_data: parsed JSON dict
        keyword: 'chara' or 'ccv3' indicating the spec source
        source: 'base64' or 'raw'
    
    Priority: ccv3 > chara (V3 takes precedence when both exist)
    """
    result = None
    keyword_used = None
    source_used = None

    for chunk_type, chunk_data in read_png_chunks(path):
        if chunk_type not in ('tEXt', 'iTXt', 'zTXt'):
            continue

        if chunk_type == 'tEXt':
            # tEXt: keyword + null byte + text
            null_pos = chunk_data.index(0)
            keyword = chunk_data[:null_pos].decode('latin-1')
            text = chunk_data[null_pos + 1:].decode('latin-1')

            if keyword not in ('chara', 'ccv3'):
                continue

            # Try base64 decode first (SillyTavern standard)
            try:
                decoded = base64.b64decode(text)
                data = json.loads(decoded)
                # Prefer ccv3 over chara
                if keyword == 'ccv3' or keyword_used is None:
                    result = data
                    keyword_used = keyword
                    source_used = 'base64'
            except (base64.binascii.Error, json.JSONDecodeError):
                # Try raw JSON
                try:
                    data = json.loads(text)
                    if keyword == 'ccv3' or keyword_used is None:
                        result = data
                        keyword_used = keyword
                        source_used = 'raw'
                except json.JSONDecodeError:
                    continue

        elif chunk_type == 'iTXt':
            # iTXt: keyword + null + compression_flag + compression_method + 
            #       language_tag + null + translated_keyword + null + text
            null1 = chunk_data.index(0)
            keyword = chunk_data[:null1].decode('latin-1')

            if keyword not in ('chara', 'ccv3'):
                continue

            # Skip to text portion
            rest = chunk_data[null1 + 1:]
            comp_flag = rest[0]
            rest2 = rest[2:]  # skip compression_flag + compression_method
            null2 = rest2.index(0)
            rest3 = rest2[null2 + 1:]
            null3 = rest3.index(0)
            text = rest3[null3 + 1:].decode('utf-8')

            if comp_flag == 0:
                try:
                    data = json.loads(text)
                    if keyword == 'ccv3' or keyword_used is None:
                        result = data
                        keyword_used = keyword
                        source_used = 'iTXt_raw'
                except json.JSONDecodeError:
                    try:
                        decoded = base64.b64decode(text)
                        data = json.loads(decoded)
                        if keyword == 'ccv3' or keyword_used is None:
                            result = data
                            keyword_used = keyword
                            source_used = 'iTXt_base64'
                    except (base64.binascii.Error, json.JSONDecodeError):
                        continue

    return result, keyword_used, source_used


def extract_and_save(png_path, output_path=None, dump=False):
    """Extract JSON from PNG and save/dump."""
    result, keyword, source = extract_json_from_png(png_path)

    if result is None:
        print(f"✗ No character card data found in: {png_path}", file=sys.stderr)
        return False

    json_str = json.dumps(result, ensure_ascii=False, indent=2)

    if dump:
        print(json_str)
        print(f"# Source: {keyword} ({source})", file=sys.stderr)
        return True

    if output_path:
        out = output_path
    else:
        base_name = os.path.splitext(png_path)[0]
        out = base_name + '.json'

    with open(out, 'w', encoding='utf-8') as f:
        f.write(json_str)

    name = result.get('name') or result.get('data', {}).get('name', '(unnamed)')
    print(f"✓ Extracted [{keyword}/{source}]: {name}")
    print(f"  → {out}")
    return True


def main():
    parser = argparse.ArgumentParser(
        description='Extract character card JSON from SillyTavern PNG files'
    )
    parser.add_argument('path', help='Path to PNG file or directory of PNGs')
    parser.add_argument('-o', '--output', help='Output file path (single PNG only)')
    parser.add_argument('--dump', action='store_true',
                        help='Dump JSON to stdout instead of writing file')
    args = parser.parse_args()

    path = args.path

    if os.path.isdir(path):
        png_files = [f for f in os.listdir(path) if f.lower().endswith('.png')]
        if not png_files:
            print(f"No PNG files found in: {path}", file=sys.stderr)
            return 1

        success = 0
        fail = 0
        for fname in sorted(png_files):
            full_path = os.path.join(path, fname)
            if extract_and_save(full_path):
                success += 1
            else:
                fail += 1

        print(f"\nDone: {success} extracted, {fail} failed out of {len(png_files)}")

    else:
        if not os.path.exists(path):
            print(f"File not found: {path}", file=sys.stderr)
            return 1

        if args.output and args.dump:
            print("Cannot use both --output and --dump", file=sys.stderr)
            return 1

        extract_and_save(path, args.output, args.dump)

    return 0


if __name__ == '__main__':
    sys.exit(main())
