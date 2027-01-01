def models():
    from math import sin, cos, radians
    gold, bronze, light = '#F9B63C', '#B66023', '#FFF3CA'
    ink, teal, mint, red = '#10374A', '#13BBAF', '#91FFE1', '#FF5343'
    box, ball, tube, gem = 'box', 'ball', 'tube', 'gem'
    result = {}

    def add(shape, color, x, y, z, w, h, d, pitch=0, roll=0):
        parts.append([shape, color, x/1000, y/1000, z/1000,
                      w/1000, h/1000, d/1000, pitch, 0, roll])

    def ring(color, y, size, h):
        add(tube, color, 0, y, 0, size, h, size)

    def leather(enamel):
        ring(ink, 140, 75, 280)
        ring(gold, 22, 108, 32)
        ring(enamel, 45, 95, 20)
        for y in range(66, 230, 27):
            add(tube, '#934432', 0, y, 0, 91, 24, 91, roll=-9)
        ring(gold, 253, 112, 34)
        ring(enamel, 282, 92, 26)
        ring(light, 298, 102, 9)

    parts = result['fork'] = []
    leather(teal)
    ring(bronze, 346, 88, 91)
    add(box, gold, 0, 384, 0, 278, 72, 76)
    for s in (-1, 1):
        x = 121*s
        add(box, gold, x, 560, 0, 56, 340, 71)
        add(box, light, x-13, 553, -36, 8, 280, 4)
        add(ball, bronze, x, 388, 0, 84, 84, 90)
        add(tube, gold, x, 390, -43, 46, 18, 46, 90)
        add(gem, teal, x, 390, -54, 31, 37, 20)
        add(box, ink, x, 726, 0, 69, 72, 85)
        add(box, teal, x, 726, 0, 72, 49, 89)
        add(gem, mint, x, 726, -46, 32, 43, 11)
        add(box, gold, x, 777, 0, 71, 46, 90)
        add(box, light, x, 793, -45, 62, 7, 3)
    add(tube, ink, 0, 389, 0, 155, 105, 155, 90)
    add(tube, gold, 0, 389, -57, 130, 23, 130, 90)
    add(gem, red, 0, 393, -68, 87, 111, 57)
    add(gem, light, -14, 411, -82, 19, 31, 10)
    ring(gold, 474, 23, 94)
    add(gem, teal, 0, 557, 0, 75, 136, 68)
    add(gem, mint, -8, 568, -22, 31, 68, 26)

    parts = result['fan'] = []
    leather(red)
    add(tube, ink, 0, 433, 53, 60, 285, 60, 12)
    add(ball, bronze, 0, 580, 54, 131, 131, 133)
    for angle in range(0, 360, 60):
        c, s = cos(radians(angle)), sin(radians(angle))
        def blade(shape, color, x, y, z, w, h, d):
            add(shape, color, x*c-y*s, 580+x*s+y*c, z, w, h, d, roll=angle)
        blade(box, gold, 0, 98, 0, 33, 141, 28)
        blade(gem, teal, 18, 137, -10, 98, 166, 55)
        blade(gem, mint, 29, 145, -24, 65, 129, 40)
        blade(gem, light, 19, 187, -27, 23, 44, 21)
    add(tube, ink, 0, 580, -20, 151, 60, 151, 90)
    add(tube, gold, 0, 580, -52, 128, 30, 128, 90)
    add(ball, red, 0, 580, -66, 99, 99, 77)
    add(gem, light, -14, 599, -97, 22, 37, 16)

    parts = result['horn'] = []
    leather(red)
    ring(gold, 390, 78, 194)
    ring(ink, 440, 103, 64)
    ring(red, 480, 124, 37)
    add('cone', gold, 0, 591, 9, 391, 320, 210, 166)
    add(tube, bronze, 0, 727, -25, 380, 38, 211, -14)
    add(tube, red, 0, 741, -28, 411, 25, 239, -14)
    tilt = radians(14)
    lip = 800 - 15*cos(tilt) - 126*sin(tilt)
    add(tube, gold, 0, lip, -31, 430, 30, 252, -14)
    add(tube, ink, 0, 770, -35, 381, 4, 209, -14)
    add(gem, light, -85, 726, -141, 91, 15, 23)
    for s in (-1, 1):
        add(tube, bronze, s*89, 473, -24, 58, 19, 58)
        add(box, gold, s*77, 353, 0, 144, 33, 32)
        add(tube, gold, s*135, 407, 0, 35, 106, 35)
        add(ball, gold, s*135, 353, 0, 41, 41, 41)
        add(box, gold, s*94, 457, 0, 110, 32, 32)
        add(tube, ink, s*89, 421, -24, 51, 172, 53)
        add(tube, gold, s*89, 512, -24, 24, 55, 25)
        add(tube, teal, s*89, 544, -24, 69, 21, 68)
        add(ball, light, s*89, 555, -24, 55, 13, 52)
    return result
