def models():
    from math import atan2, degrees, hypot

    ivory, red, gold = '#FFF2CD', '#E84139', '#FFB633'
    blue, aqua = '#103D50', '#23CDC3'
    oak, dark = '#B8582C', '#622E26'
    ship = []

    def add(shape, color, x, y, z, w, h, d, rx=0, ry=0, rz=0):
        ship.append([shape, color, x, y, z, w, h, d, rx, ry, rz])

    # Nested silk panels and two brass girdles
    for color, length, size in [(red, 10.9, 3.02), (ivory, 9.68, 3.48),
                                (red, 8, 3.88), (ivory, 6, 4.16)]:
        add('ball', color, .35, 1.42, 0, length, size, size)
    for side in (-1, 1):
        add('tube', gold, .35+2.63*side, 1.42, 0, 3.12, .15, 3.12, rz=90)
        # Compass rose on each flank
        add('tube', gold, .35, 1.42, 1.98*side, 1.4, .26, 1.4, 90)
        add('tube', blue, .35, 1.42, 2.11*side, 1.17, .09, 1.17, 90)
        add('gem', aqua, .35, 1.42, 2.16*side, 1, .34, .14)
        add('gem', gold, .35, 1.42, 2.18*side, .39, 1.38, .21)

        # Swept tail feathers
        add('gem', red, -4.48, 1.42+side, 0, 2.55, 2.33, .52, rz=33*side)
        add('gem', blue, -4.51, 1.42, 1.15*side, 2.5, .49, 3.16, ry=-31*side)

    add('tube', blue, 5.55, 1.42, 0, 1.13, .36, 1.13, rz=90)
    add('cone', gold, 6.09, 1.42, 0, 1.04, .82, 1.04, rz=-90)
    add('tube', blue, -5.26, 1.42, 0, 1.09, .98, 1.09, rz=90)
    add('tube', gold, -5.84, 1.42, 0, .45, .74, .45, rz=90)
    for angle in (27, 117):
        add('ball', oak, -6.13, 1.42, 0, .25, 3.78, .38, angle)
    add('ball', gold, -6.23, 1.42, 0, .54, .63, .63)

    # Boat hull, gilded rail and wheelhouse
    add('ball', dark, .31, -2.79, 0, 5.23, 1.42, 1.85)
    add('ball', oak, .31, -2.56, 0, 5.78, 1.32, 2)
    add('box', gold, .31, -2.22, 0, 5.22, .15, 1.8)
    add('box', dark, .31, -2.08, 0, 5.12, .16, 1.72)
    add('gem', gold, 2.97, -2.18, 0, 1.58, .74, 1.46, rz=25)
    add('box', blue, .8, -1.67, 0, 2.28, .75, 1.4)
    add('box', aqua, 1.94, -1.66, 0, .08, .45, 1.15)
    add('box', red, .8, -1.23, 0, 2.63, .21, 1.69)
    add('box', gold, .8, -1.35, 0, 2.68, .08, 1.74)
    add('tube', blue, -1.38, -1.61, 0, .48, .98, .48, rz=12)
    add('tube', gold, -1.47, -1.16, 0, .59, .16, .59, rz=12)
    for side in (-1, 1):
        for x in (.09, .8, 1.51):
            add('box', aqua, x, -1.69, .7*side, .57, .44, .08)
        for i in range(-2, 3):
            z = side*(.99-.034*i*i)
            add('tube', gold, .31+i*.68, -2.65, z, .41, .17, .41, 90)
            add('tube', blue, .31+i*.68, -2.65, z+.09*side, .27, .08, .27, 90)
        for top, foot in [(-3.1, -1.95), (-1.65, -.91), (2.98, 2.52)]:
            angle = degrees(atan2(foot-top, 3))
            add('tube', dark, (top+foot)/2, -.6, .8*side,
                .082, hypot(top-foot, 3), .082, rz=angle)
            add('ball', gold, foot, -2, .8*side, .24, .24, .24)

    cloud = []
    for x, y, z, w, h, d in [
        (0, -.55, 0, 12, 2.1, 6), (-4.9, 0, .3, 4.2, 2.15, 3.7),
        (-3, .58, -.3, 4.5, 3.06, 4), (-.8, 1, .5, 5.5, 4.3, 5.1),
        (1.9, .63, .2, 4.8, 3.24, 4.3), (4.7, .05, 0, 4.6, 2.1, 3.4),
        (.6, .08, -2, 5, 2.72, 3.5), (2.3, .04, 2, 4, 2, 3.4)]:
        cloud.append(['ball', '#E0F3FA' if y<0 else '#FFFDFA',
                      x, y, z, w, h, d, 0, 0, 0])
    return {'ship': ship, 'cloud': cloud}
