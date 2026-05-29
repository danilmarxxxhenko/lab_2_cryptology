# ============================================================
#  Лабораторна робота: Реалізація алгоритму 3DES (Triple DES)
#  Мова: Python 3
#  Студент: [Ваше ім'я]
# ============================================================

# ─── Таблиці підстановок та перестановок ──────────────────────────────────────

# Початкова перестановка (IP)
IP = [
    58, 50, 42, 34, 26, 18, 10,  2,
    60, 52, 44, 36, 28, 20, 12,  4,
    62, 54, 46, 38, 30, 22, 14,  6,
    64, 56, 48, 40, 32, 24, 16,  8,
    57, 49, 41, 33, 25, 17,  9,  1,
    59, 51, 43, 35, 27, 19, 11,  3,
    61, 53, 45, 37, 29, 21, 13,  5,
    63, 55, 47, 39, 31, 23, 15,  7,
]

# Фінальна перестановка (IP^-1)
IP_INV = [
    40,  8, 48, 16, 56, 24, 64, 32,
    39,  7, 47, 15, 55, 23, 63, 31,
    38,  6, 46, 14, 54, 22, 62, 30,
    37,  5, 45, 13, 53, 21, 61, 29,
    36,  4, 44, 12, 52, 20, 60, 28,
    35,  3, 43, 11, 51, 19, 59, 27,
    34,  2, 42, 10, 50, 18, 58, 26,
    33,  1, 41,  9, 49, 17, 57, 25,
]

# Таблиця вибору ключа PC-1 (64 → 56 біт, видаляємо біти парності)
PC1 = [
    57, 49, 41, 33, 25, 17,  9,
     1, 58, 50, 42, 34, 26, 18,
    10,  2, 59, 51, 43, 35, 27,
    19, 11,  3, 60, 52, 44, 36,
    63, 55, 47, 39, 31, 23, 15,
     7, 62, 54, 46, 38, 30, 22,
    14,  6, 61, 53, 45, 37, 29,
    21, 13,  5, 28, 20, 12,  4,
]

# Таблиця вибору ключа PC-2 (56 → 48 біт)
PC2 = [
    14, 17, 11, 24,  1,  5,
     3, 28, 15,  6, 21, 10,
    23, 19, 12,  4, 26,  8,
    16,  7, 27, 20, 13,  2,
    41, 52, 31, 37, 47, 55,
    30, 40, 51, 45, 33, 48,
    44, 49, 39, 56, 34, 53,
    46, 42, 50, 36, 29, 32,
]

# Кількість зсувів для кожного з 16 раундів
SHIFTS = [1, 1, 2, 2, 2, 2, 2, 2, 1, 2, 2, 2, 2, 2, 2, 1]

# Розширення E (32 → 48 біт)
E = [
    32,  1,  2,  3,  4,  5,
     4,  5,  6,  7,  8,  9,
     8,  9, 10, 11, 12, 13,
    12, 13, 14, 15, 16, 17,
    16, 17, 18, 19, 20, 21,
    20, 21, 22, 23, 24, 25,
    24, 25, 26, 27, 28, 29,
    28, 29, 30, 31, 32,  1,
]

# Пряма перестановка P (32 біти)
P = [
    16,  7, 20, 21, 29, 12, 28, 17,
     1, 15, 23, 26,  5, 18, 31, 10,
     2,  8, 24, 14, 32, 27,  3,  9,
    19, 13, 30,  6, 22, 11,  4, 25,
]

# S-блоки (8 штук, кожен 4×16)
S_BOXES = [
    [   # S1
        [14,  4, 13,  1,  2, 15, 11,  8,  3, 10,  6, 12,  5,  9,  0,  7],
        [ 0, 15,  7,  4, 14,  2, 13,  1, 10,  6, 12, 11,  9,  5,  3,  8],
        [ 4,  1, 14,  8, 13,  6,  2, 11, 15, 12,  9,  7,  3, 10,  5,  0],
        [15, 12,  8,  2,  4,  9,  1,  7,  5, 11,  3, 14, 10,  0,  6, 13],
    ],
    [   # S2
        [15,  1,  8, 14,  6, 11,  3,  4,  9,  7,  2, 13, 12,  0,  5, 10],
        [ 3, 13,  4,  7, 15,  2,  8, 14, 12,  0,  1, 10,  6,  9, 11,  5],
        [ 0, 14,  7, 11, 10,  4, 13,  1,  5,  8, 12,  6,  9,  3,  2, 15],
        [13,  8, 10,  1,  3, 15,  4,  2, 11,  6,  7, 12,  0,  5, 14,  9],
    ],
    [   # S3
        [10,  0,  9, 14,  6,  3, 15,  5,  1, 13, 12,  7, 11,  4,  2,  8],
        [13,  7,  0,  9,  3,  4,  6, 10,  2,  8,  5, 14, 12, 11, 15,  1],
        [13,  6,  4,  9,  8, 15,  3,  0, 11,  1,  2, 12,  5, 10, 14,  7],
        [ 1, 10, 13,  0,  6,  9,  8,  7,  4, 15, 14,  3, 11,  5,  2, 12],
    ],
    [   # S4
        [ 7, 13, 14,  3,  0,  6,  9, 10,  1,  2,  8,  5, 11, 12,  4, 15],
        [13,  8, 11,  5,  6, 15,  0,  3,  4,  7,  2, 12,  1, 10, 14,  9],
        [10,  6,  9,  0, 12, 11,  7, 13, 15,  1,  3, 14,  5,  2,  8,  4],
        [ 3, 15,  0,  6, 10,  1, 13,  8,  9,  4,  5, 11, 12,  7,  2, 14],
    ],
    [   # S5
        [ 2, 12,  4,  1,  7, 10, 11,  6,  8,  5,  3, 15, 13,  0, 14,  9],
        [14, 11,  2, 12,  4,  7, 13,  1,  5,  0, 15, 10,  3,  9,  8,  6],
        [ 4,  2,  1, 11, 10, 13,  7,  8, 15,  9, 12,  5,  6,  3,  0, 14],
        [11,  8, 12,  7,  1, 14,  2, 13,  6, 15,  0,  9, 10,  4,  5,  3],
    ],
    [   # S6
        [12,  1, 10, 15,  9,  2,  6,  8,  0, 13,  3,  4, 14,  7,  5, 11],
        [10, 15,  4,  2,  7, 12,  9,  5,  6,  1, 13, 14,  0, 11,  3,  8],
        [ 9, 14, 15,  5,  2,  8, 12,  3,  7,  0,  4, 10,  1, 13, 11,  6],
        [ 4,  3,  2, 12,  9,  5, 15, 10, 11, 14,  1,  7,  6,  0,  8, 13],
    ],
    [   # S7
        [ 4, 11,  2, 14, 15,  0,  8, 13,  3, 12,  9,  7,  5, 10,  6,  1],
        [13,  0, 11,  7,  4,  9,  1, 10, 14,  3,  5, 12,  2, 15,  8,  6],
        [ 1,  4, 11, 13, 12,  3,  7, 14, 10, 15,  6,  8,  0,  5,  9,  2],
        [ 6, 11, 13,  8,  1,  4, 10,  7,  9,  5,  0, 15, 14,  2,  3, 12],
    ],
    [   # S8
        [13,  2,  8,  4,  6, 15, 11,  1, 10,  9,  3, 14,  5,  0, 12,  7],
        [ 1, 15, 13,  8, 10,  3,  7,  4, 12,  5,  6, 11,  0, 14,  9,  2],
        [ 7, 11,  4,  1,  9, 12, 14,  2,  0,  6, 10, 13, 15,  3,  5,  8],
        [ 2,  1, 14,  7,  4, 10,  8, 13, 15, 12,  9,  0,  3,  5,  6, 11],
    ],
]


# ─── Допоміжні функції ────────────────────────────────────────────────────────

def bytes_to_bits(data: bytes) -> list[int]:
    """Перетворює байти у список бітів (MSB першим)."""
    bits = []
    for byte in data:
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)
    return bits


def bits_to_bytes(bits: list[int]) -> bytes:
    """Перетворює список бітів назад у байти."""
    result = bytearray()
    for i in range(0, len(bits), 8):
        byte = 0
        for bit in bits[i:i + 8]:
            byte = (byte << 1) | bit
        result.append(byte)
    return bytes(result)


def permute(bits: list[int], table: list[int]) -> list[int]:
    """Виконує перестановку бітів згідно з таблицею (нумерація з 1)."""
    return [bits[pos - 1] for pos in table]


def xor(bits_a: list[int], bits_b: list[int]) -> list[int]:
    """Побітове XOR двох списків бітів однакової довжини."""
    return [a ^ b for a, b in zip(bits_a, bits_b)]


def left_shift(bits: list[int], n: int) -> list[int]:
    """Циклічний зсув вліво на n позицій."""
    return bits[n:] + bits[:n]


# ─── Розклад підключів (Key Schedule) ────────────────────────────────────────

def generate_subkeys(key: bytes) -> list[list[int]]:
    """
    Генерує 16 підключів для DES із 64-бітного ключа.
    Кожен підключ має довжину 48 біт.
    """
    key_bits = bytes_to_bits(key)            # 64 біти
    key_56 = permute(key_bits, PC1)          # 56 біт (видалено біти парності)

    C = key_56[:28]                          # Ліва половина
    D = key_56[28:]                          # Права половина

    subkeys = []
    for shift in SHIFTS:
        C = left_shift(C, shift)
        D = left_shift(D, shift)
        CD = C + D                           # 56 біт
        subkey = permute(CD, PC2)            # 48 біт
        subkeys.append(subkey)

    return subkeys


# ─── Функція Фейстеля ─────────────────────────────────────────────────────────

def feistel_f(right: list[int], subkey: list[int]) -> list[int]:
    """
    Функція f Фейстеля:
      1. Розширення R (32→48 біт) через таблицю E
      2. XOR з підключем
      3. Підстановка через S-блоки (48→32 біт)
      4. Перестановка P
    """
    # Крок 1: розширення
    expanded = permute(right, E)             # 48 біт

    # Крок 2: XOR із підключем
    xored = xor(expanded, subkey)           # 48 біт

    # Крок 3: S-блоки — 8 груп по 6 біт → 8 груп по 4 біти = 32 біти
    s_output = []
    for i in range(8):
        block = xored[i * 6:(i + 1) * 6]
        # Рядок: перший та останній біт (0..3)
        row = (block[0] << 1) | block[5]
        # Стовпець: чотири середні біти (0..15)
        col = (block[1] << 3) | (block[2] << 2) | (block[3] << 1) | block[4]
        val = S_BOXES[i][row][col]
        # Конвертуємо 4-бітне число у біти
        s_output += [(val >> (3 - j)) & 1 for j in range(4)]

    # Крок 4: перестановка P
    return permute(s_output, P)             # 32 біти


# ─── Один DES ─────────────────────────────────────────────────────────────────

def des(block: bytes, key: bytes, encrypt: bool = True) -> bytes:
    """
    Шифрування / розшифрування одного 64-бітного блоку алгоритмом DES.

    :param block:   8 байт відкритого тексту або шифротексту
    :param key:     8 байт ключа
    :param encrypt: True → шифрування, False → розшифрування
    :return:        8 байт результату
    """
    bits = bytes_to_bits(block)
    bits = permute(bits, IP)                 # Початкова перестановка

    L = bits[:32]
    R = bits[32:]

    subkeys = generate_subkeys(key)
    if not encrypt:
        subkeys = subkeys[::-1]             # При розшифруванні — зворотний порядок підключів

    # 16 раундів мережі Фейстеля
    for i in range(16):
        new_R = xor(L, feistel_f(R, subkeys[i]))
        L = R
        R = new_R

    # Об'єднання та фінальна перестановка
    combined = R + L                        # Зверніть увагу: R і L міняються місцями
    result = permute(combined, IP_INV)
    return bits_to_bytes(result)


# ─── 3DES (Triple DES, режим EDE) ────────────────────────────────────────────

def triple_des(block: bytes, key1: bytes, key2: bytes, key3: bytes,
               encrypt: bool = True) -> bytes:
    """
    3DES у режимі EDE (Encrypt–Decrypt–Encrypt):
      Шифрування : E(K1) → D(K2) → E(K3)
      Розшифрування: D(K3) → E(K2) → D(K1)

    :param block:   8 байт даних
    :param key1, key2, key3: три 8-байтові DES-ключі
    :param encrypt: True → шифрування, False → розшифрування
    :return:        8 байт результату
    """
    if encrypt:
        step1 = des(block, key1, encrypt=True)   # E(K1)
        step2 = des(step1, key2, encrypt=False)  # D(K2)
        step3 = des(step2, key3, encrypt=True)   # E(K3)
    else:
        step1 = des(block, key3, encrypt=False)  # D(K3)
        step2 = des(step1, key2, encrypt=True)   # E(K2)
        step3 = des(step2, key1, encrypt=False)  # D(K1)
    return step3


# ─── Допоміжні функції для ECB-режиму (блочне шифрування) ────────────────────

BLOCK_SIZE = 8  # DES працює з 64-бітними (8-байтовими) блоками


def pad(data: bytes) -> bytes:
    """
    PKCS#7 доповнення: додає байти зі значенням, рівним кількості
    доданих байтів, щоб довжина даних була кратна BLOCK_SIZE.
    """
    pad_len = BLOCK_SIZE - (len(data) % BLOCK_SIZE)
    return data + bytes([pad_len] * pad_len)


def unpad(data: bytes) -> bytes:
    """Видаляє PKCS#7 доповнення після розшифрування."""
    pad_len = data[-1]
    return data[:-pad_len]


def triple_des_ecb_encrypt(plaintext: bytes,
                            key1: bytes, key2: bytes, key3: bytes) -> bytes:
    """
    3DES-ECB шифрування повідомлення довільної довжини.
    Кожен 8-байтовий блок шифрується незалежно.
    """
    padded = pad(plaintext)
    ciphertext = b""
    for i in range(0, len(padded), BLOCK_SIZE):
        block = padded[i:i + BLOCK_SIZE]
        ciphertext += triple_des(block, key1, key2, key3, encrypt=True)
    return ciphertext


def triple_des_ecb_decrypt(ciphertext: bytes,
                            key1: bytes, key2: bytes, key3: bytes) -> bytes:
    """
    3DES-ECB розшифрування.
    """
    plaintext = b""
    for i in range(0, len(ciphertext), BLOCK_SIZE):
        block = ciphertext[i:i + BLOCK_SIZE]
        plaintext += triple_des(block, key1, key2, key3, encrypt=False)
    return unpad(plaintext)


# ─── Демонстрація роботи ──────────────────────────────────────────────────────

def main():
    print("=" * 56)
    print("     Лабораторна робота: Алгоритм 3DES (Triple DES)")
    print("=" * 56)

    # Три незалежні 8-байтові DES-ключі (разом 192 біти / 168 ефективних)
    key1 = b"Key_One!"   # 8 байт
    key2 = b"Key_Two?"   # 8 байт
    key3 = b"Key3###!"   # 8 байт

    message = "Привіт, це секретне повідомлення!"
    plaintext = message.encode("utf-8")

    print(f"\n[Вхідний текст] : {message}")
    print(f"[Ключ 1]        : {key1}")
    print(f"[Ключ 2]        : {key2}")
    print(f"[Ключ 3]        : {key3}")

    # --- Шифрування ---
    ciphertext = triple_des_ecb_encrypt(plaintext, key1, key2, key3)
    print(f"\n[Шифротекст HEX]: {ciphertext.hex()}")
    print(f"[Шифротекст]    : {ciphertext}")

    # --- Розшифрування ---
    decrypted = triple_des_ecb_decrypt(ciphertext, key1, key2, key3)
    decoded = decrypted.decode("utf-8")
    print(f"\n[Розшифрований] : {decoded}")

    # --- Перевірка ---
    ok = plaintext == decrypted
    print(f"\n[Перевірка]     : {'✓ Успішно! Повідомлення збігається.' if ok else '✗ Помилка!'}")

    # --- Тест: сумісність DES із зворотнім ключем ---
    print("\n" + "-" * 56)
    print("Тест одного DES-блоку:")
    block = b"Testblok"
    key  = b"SecretK1"
    enc = des(block, key, encrypt=True)
    dec = des(enc,   key, encrypt=False)
    print(f"  Відкритий текст : {block}")
    print(f"  Зашифровано     : {enc.hex()}")
    print(f"  Розшифровано    : {dec}")
    print(f"  Результат       : {'✓ ОК' if dec == block else '✗ Помилка'}")

    # --- Тест: якщо K1 == K2 == K3, 3DES = DES ---
    print("\n" + "-" * 56)
    print("Тест зворотної сумісності (K1=K2=K3 → 3DES ≡ DES):")
    k = b"SameKey!"
    enc_3des = triple_des(block, k, k, k, encrypt=True)
    enc_des  = des(block, k, encrypt=True)
    print(f"  DES-шифротекст  : {enc_des.hex()}")
    print(f"  3DES-шифротекст : {enc_3des.hex()}")
    print(f"  Збігаються      : {'✓ Так' if enc_des == enc_3des else '✗ Ні'}")


if __name__ == "__main__":
    main()
