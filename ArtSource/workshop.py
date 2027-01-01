def models():
    from math import cos, sin, radians
    parts = []
    navy, teal, mint = '#14384D', '#0B9896', '#56E3CF'
    red, cream, pearl = '#FC574D', '#FFF1C8', '#FFFAEF'
    gold, brass, copper = '#FFCA56', '#DE8B2D', '#983B2F'

    def add(shape, color, x, y, z, w, h, d, rx=0, ry=0, rz=0):
        parts.append([shape, color, x, y, z, w, h, d, rx, ry, rz])

    # Enamel counter with a brass foot and pearl crest
    add('box', navy, 0, .37, 0, 2.58, .74, 1.72)
    add('box', brass, 0, .13, 0, 2.68, .09, 1.78)
    add('box', teal, 0, .44, 0, 2.62, .49, 1.75)
    add('box', gold, 0, .73, 0, 2.73, .07, 1.84)
    add('box', navy, 0, .81, 0, 2.78, .11, 1.9)
    add('tube', gold, 0, .43, -.89, .57, .12, .57, 90)
    add('tube', navy, 0, .43, -.95, .46, .06, .46, 90)
    add('ball', pearl, 0, .43, -.99, .32, .32, .19)
    for side in (-1, 1):
        add('gem', gold, side*.76, .43, -.89, .74, .15, .1)
        x = side*1.17
        add('tube', navy, x, 1.67, .32, .18, 1.66, .18)
        add('tube', brass, x, 1.06, .32, .24, .42, .24)
        add('tube', gold, x, 2.3, .32, .27, .22, .27)
        add('box', teal, x, 2.19, -.12, .13, .14, 1.34, -19)
        add('ball', gold, side*1.5, 2.58, .32, .17, .17, .17)

    # Divided trays of heaped pearls
    for z in (-.81, -.08):
        add('box', brass, 0, .94, z, 2.48, .19, .07)
    for x in (-1.2, -.4, .4, 1.2):
        add('box', gold, x, .94, -.445, .08, .2, .73)
    for x, color in [(-.8, mint), (0, pearl), (.8, '#FF9C83')]:
        for dx, y, z in [(-.19,1,-.58), (.14,1,-.59), (0,1,-.3),
                         (-.14,1.19,-.4), (.16,1.21,-.42), (0,1.38,-.46)]:
            add('ball', color, x+dx, y, z, .34, .34, .34)

    # Striped canvas with scalloped hem
    for i in range(-3, 4):
        x = i*.42
        color = red if i%2 else cream
        add('box', color, x, 2.33, -.39, .42, .1, 1.53, -19)
        add('box', color, x, 2.37, .69, .42, .1, .87, 29)
        add('box', color, x, 2, -1.08, .42, .19, .09)
        add('ball', color, x, 1.91, -1.08, .42, .31, .1)
        add('ball', gold, x, 1.78, -1.11, .09, .1, .09)
    add('tube', gold, 0, 2.58, .32, .15, 3, .15, 0, 0, 90)
    add('box', gold, 0, 2.08, -1.13, 2.96, .055, .06)

    # Four paddle wind rotor on the left
    add('tube', copper, -.9, 2.89, .32, .12, .8, .12)
    for angle in range(25, 360, 90):
        a = radians(angle)
        add('box', teal, -.9-.32*sin(a), 3.23+.32*cos(a), .2,
            .18, .51, .08, 0, 0, angle)
        add('box', cream, -.9-.49*sin(a), 3.23+.49*cos(a), .2,
            .19, .08, .09, 0, 0, angle)
    add('tube', gold, -.9, 3.23, .18, .34, .21, .34, 90)
    add('ball', red, -.9, 3.23, .05, .2, .2, .16)

    # Curved neck and flared speaking trumpet
    add('tube', brass, .27, 2.67, .32, .32, .34, .32)
    add('ball', gold, .27, 2.8, .32, .34, .34, .34)
    def bell(t, color, diameter, length, flare=False):
        add('cone' if flare else 'tube', color,
            .27+.392*t, 2.8+.588*t, .32-.708*t,
            diameter, length, diameter, 126 if flare else -54, -29)
    bell(.17, brass, .29, .35)
    bell(.45, brass, 1.22, .8, True)
    bell(.27, gold, .41, .09)
    bell(.85, gold, 1.32, .1)
    bell(.9, copper, 1.14, .025)
    bell(.92, navy, .72, .025)
    return {'mill': parts}
