import string

ALPHABET = string.ascii_uppercase


def rail_fence_encrypt(text, rails):
    if rails <= 1 or rails >= max(len(text), 2):
        return text

    rows = ["" for _ in range(rails)]
    row = 0
    direction = 1

    for character in text:
        rows[row] += character
        if row == 0:
            direction = 1
        elif row == rails - 1:
            direction = -1
        row += direction

    return "".join(rows)


def rail_fence_decrypt(ciphertext, rails):
    if rails <= 1 or rails >= max(len(ciphertext), 2):
        return ciphertext

    pattern = []
    row = 0
    direction = 1
    for _ in ciphertext:
        pattern.append(row)
        if row == 0:
            direction = 1
        elif row == rails - 1:
            direction = -1
        row += direction

    counts = [pattern.count(r) for r in range(rails)]
    rail_chars = []
    position = 0
    for count in counts:
        rail_chars.append(list(ciphertext[position:position + count]))
        position += count

    indexes = [0] * rails
    plaintext = []
    for rail in pattern:
        plaintext.append(rail_chars[rail][indexes[rail]])
        indexes[rail] += 1

    return "".join(plaintext)


def is_valid_mono_key(key):
    normalized = key.upper()
    return len(normalized) == 26 and set(normalized) == set(ALPHABET)


def mono_encrypt(text, key):
    key = key.upper()
    mapping = dict(zip(ALPHABET, key))
    result = []
    for character in text:
        upper = character.upper()
        if upper in mapping:
            converted = mapping[upper]
            result.append(converted if character.isupper() else converted.lower())
        else:
            result.append(character)
    return "".join(result)


def mono_decrypt(text, key):
    key = key.upper()
    reverse_mapping = {cipher: plain for plain, cipher in zip(ALPHABET, key)}
    result = []
    for character in text:
        upper = character.upper()
        if upper in reverse_mapping:
            converted = reverse_mapping[upper]
            result.append(converted if character.isupper() else converted.lower())
        else:
            result.append(character)
    return "".join(result)
