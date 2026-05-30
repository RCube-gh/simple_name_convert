import sys
import codecs
import base64
import hashlib

def rule30_scramble(input_bytes, generations=16):
    """Performs 1D Cellular Automaton (Rule 30) for chaotic bit-mixing."""
    cells = []
    for b in input_bytes:
        cells.extend([int(x) for x in f"{b:08b}"])
    
    for _ in range(generations):
        left = cells[-1:] + cells[:-1]
        right = cells[1:] + cells[:1]
        cells = [l ^ (c | r) for l, c, r in zip(left, cells, right)]
        
    out_bytes = bytearray()
    for i in range(0, len(cells), 8):
        chunk = cells[i:i+8]
        if len(chunk) == 8:
            num = sum(b << (7 - idx) for idx, b in enumerate(chunk))
            out_bytes.append(num)
    return bytes(out_bytes)

def base36_encode(number):
    """Encodes a massive integer into a base36 string (0-9, a-z)."""
    if number == 0:
        return '0'
    
    chars = '0123456789abcdefghijklmnopqrstuvwxyz'
    result = ''
    while number > 0:
        number, i = divmod(number, 36)
        result = chars[i] + result
    return result

def generate_throwaway_id(word, length=12):
    # [SECURITY] Hidden salt to prevent dictionary brute-force attacks
    INTERNAL_SALT = "REDACTED"
    
    # 1. Salt Combination
    raw_input = f"{word}_{INTERNAL_SALT}"
    
    # 2. Base64 Encoding
    b64_encoded = base64.b64encode(raw_input.encode('utf-8')).decode('utf-8')
    
    # 3. ROT13 Obfuscation
    rot13_encoded = codecs.encode(b64_encoded, 'rot_13')
    
    # 4. XOR Masking (New Element: Flip bits using a fixed hex key 0xAA)
    xor_bytes = bytes([b ^ 0xAA for b in rot13_encoded.encode('utf-8')])
    
    # 5. Cellular Automaton (Rule 30)
    ca_scrambled = rule30_scramble(xor_bytes)
    
    # 6. SHA-256 (Final Irreversible Cryptographic Layer)
    hash_obj = hashlib.sha256(ca_scrambled)
    hash_int = int(hash_obj.hexdigest(), 16)
    
    # 7. Base36 Formatting (Ensures only lowercase a-z and 0-9)
    return base36_encode(hash_int)[:length]

def main():
    print("Enter a source word to generate a secure ID:")
    input_word = sys.stdin.readline().strip()
    
    if not input_word:
        print("Error: Input word cannot be empty.", file=sys.stderr)
        sys.exit(1)
        
    generated_id = generate_throwaway_id(input_word)
    print(f"Generated ID: {generated_id}")

if __name__ == "__main__":
    main()
