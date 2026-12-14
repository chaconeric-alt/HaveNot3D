"""lounge_schemes.py - the lounge kit's colour schemes, as data (no Blender needed: the level scripts read it too).
Each scheme gives its roles' colours (lounge_parts.py says what each role is), as the eye sees them; the trim with its
metal finish and the table top with its roughness. The first six are the six concept pictures' (docs/lounge/); crimson
is a casino's private room, blush Port Liberty's House of Affections, neon its violet."""


def rgb(h):
    h = h.lstrip('#')
    return tuple(round(int(h[i:i + 2], 16) / 255.0, 3) for i in (0, 2, 4))


# Each scheme: its roles' colours (hex, as the eye sees them); trim and top with their finish.
FINISH = {'chrome': (1.0, 0.12), 'brass': (0.9, 0.28), 'bronze': (0.85, 0.35), 'pewter': (0.8, 0.4),
          'copper': (0.9, 0.3), 'gold': (1.0, 0.2), 'black': (0.8, 0.22), 'rose': (0.9, 0.25)}
SCHEMES = {
    # the house look, and the first picture's: white gloss over graphite, pale grey seats, teal pillows, cyan light
    'ivory': dict(title='Ivory and Graphite', shell='#e6e4df', frame='#2a2d33', seat='#b9bdc4', cushion='#2aa9b8',
                  accent='#3d4450', trim=('#cfd3d8', 'chrome'), glow='#33e6ff', top=('#16181c', 0.08), rug='#4a4f57'),
    # black gloss and white leather, the noir media lounge
    'noir': dict(title='Noir', shell='#141519', frame='#24262c', seat='#e4e5e8', cushion='#101114',
                 accent='#2c3038', trim=('#c8ccd2', 'chrome'), glow='#29d8ff', top=('#0b0c0e', 0.05), rug='#2a2c31'),
    # the conversation pit: cream, teal leather, brass and rattan, a walnut table
    'lagoon': dict(title='Lagoon', shell='#ddd4c0', frame='#3a3430', seat='#2f8f99', cushion='#1f6f78',
                   accent='#c9a45c', trim=('#c9a45c', 'brass'), glow='#5ff0ff', top=('#5a3a24', 0.35), rug='#cfc3a5'),
    # grey and jade, mint light, ivory seats with green pillows
    'jade': dict(title='Jade', shell='#5d6166', frame='#1d2023', seat='#e8e4da', cushion='#1f8a63',
                 accent='#16473a', trim=('#9aa0a4', 'pewter'), glow='#5dffc8', top=('#1a2420', 0.1), rug='#173a30'),
    # bone and deep teal, bronze, warm light: the salon with the porthole windows
    'emerald': dict(title='Emerald Salon', shell='#e9e1cf', frame='#0f3f3c', seat='#efe8d8', cushion='#1a6b66',
                    accent='#17534f', trim=('#a87b46', 'bronze'), glow='#ffe6b8', top=('#4a3020', 0.3), rug='#155a55'),
    # slate teal and tangerine, copper, under a desert sky
    'mesa': dict(title='Mesa', shell='#2d4f55', frame='#23292a', seat='#e08a2e', cushion='#c46a1c',
                 accent='#2c6b6e', trim=('#c07a4a', 'copper'), glow='#4fe8e0', top=('#e4d8c0', 0.4), rug='#3a3228'),
    # gunmetal and silver, ice-blue light, tan panels: the council ring
    'steel': dict(title='Steel', shell='#54585e', frame='#191b1e', seat='#a9adb3', cushion='#3f6c94',
                  accent='#9c7a52', trim=('#d4d8dd', 'chrome'), glow='#9fd8ff', top=('#121416', 0.12), rug='#33363b'),
    # black lacquer, oxblood velvet, gold: a casino's private room
    'crimson': dict(title='Crimson and Gold', shell='#121012', frame='#1e1416', seat='#7a1420', cushion='#c9a23a',
                    accent='#5a0f18', trim=('#d4b14a', 'gold'), glow='#ffc65a', top=('#0e0c0c', 0.06), rug='#4a0c14'),
    # pearl pink and plum, hot pink velvet, violet pillows, rose gold: Port Liberty's House of Affections
    'blush': dict(title='Blush', shell='#f3e1e6', frame='#3a1030', seat='#d6407e', cushion='#8a2fd0',
                  accent='#ff5fa8', trim=('#e0a090', 'rose'), glow='#ff6fc8', top=('#140a12', 0.06), rug='#5a1838'),
    # white and violet, magenta neon
    'neon': dict(title='Neon Violet', shell='#efeef4', frame='#2a1450', seat='#5b2a9a', cushion='#e83fb0',
                 accent='#8a2fd0', trim=('#d8dae4', 'chrome'), glow='#ff4fd8', top=('#0c0a14', 0.06), rug='#2a1450'),
}
HOUSE = 'ivory'
ROLES = ('shell', 'frame', 'seat', 'cushion', 'accent', 'trim', 'glow', 'top', 'rug')
