def models():
    arch, lock = [], []
    ivory, coral, sea = '#FFF1CD', '#F44C42', '#14C2B2'
    ink, gold, light = '#103850', '#F4AB36', '#FFE887'

    def add(parts, shape, color, x, y, z, w, h, d, tilt=0):
        for side in (-1, 1) if x else (1,):
            parts.append([shape, color, side*x, y, z, w, h, d, 0, 0, side*tilt])

    # Stepped piers and finials
    for color, y, w, h in (
        (ink, .12, .56, .24), (gold, .28, .52, .09),
        (ivory, .5, .44, .36), (sea, 2, .32, 2.72),
        (ink, .73, .42, .15), (gold, .85, .38, .09),
        (gold, 3.11, .4, .12), (ink, 3.28, .49, .23)
    ):
        add(arch, 'box', color, 1.56, y, 0, w, h, w)
    add(arch, 'cone', coral, 1.56, 3.84, 0, .51, .59, .51)
    add(arch, 'ball', gold, 1.56, 4.13, 0, .16, .16, .16)

    # Pitched roof with a gilt edge and hanging bell
    add(arch, 'box', ink, 1, 3.7, 0, 2.23, .26, .48, -21)
    add(arch, 'box', gold, 1, 3.87, 0, 2.33, .09, .59, -21)
    add(arch, 'tube', ink, .85, 3.53, 0, .045, .24, .045)
    add(arch, 'ball', gold, .85, 3.37, 0, .28, .32, .28)
    add(arch, 'cone', gold, .85, 3.37, 0, .39, .29, .39)
    add(arch, 'tube', light, .85, 3.22, 0, .4, .055, .4)
    add(arch, 'ball', coral, .85, 3.15, 0, .135, .14, .135)

    # Pennants
    add(arch, 'box', coral, 2, 2.72, 0, .42, 1.14, .06)
    add(arch, 'gem', coral, 2, 2.15, 0, .42, .64, .06)
    add(arch, 'box', gold, 2, 2.24, 0, .43, .07, .071)
    add(arch, 'gem', ivory, 2, 2.75, -.03, .31, .61, .07)
    add(arch, 'gem', sea, 2, 2.75, -.07, .18, .36, .06)

    # Lantern brackets and shades
    add(arch, 'box', ink, 1.56, 2.51, -.3, .09, .09, .62)
    add(arch, 'tube', gold, 1.56, 2.4, -.52, .07, .21, .07)
    add(arch, 'cone', ink, 1.56, 2.26, -.52, .45, .23, .45)
    add(arch, 'tube', light, 1.56, 1.98, -.52, .3, .36, .3)
    add(arch, 'tube', gold, 1.56, 1.79, -.52, .36, .08, .36)
    add(arch, 'gem', coral, 1.56, 1.69, -.52, .14, .2, .14)
    add(arch, 'box', ivory, .46, 3.91, -.26, .5, .08, .07, -21)

    arch.extend([
        ['tube', gold, 0, 4.03, 0, .89, .66, .89, 90, 0, 0],
        ['tube', ink, 0, 4.03, -.34, .74, .07, .74, 90, 0, 0],
        ['gem', ivory, 0, 4.03, -.38, .5, .69, .14, 0, 0, 0],
        ['gem', sea, 0, 4.03, -.45, .31, .48, .13, 0, 0, 0]
    ])

    # Striped barrier and padlock
    for color, y, w, h in (
        (ink, .09, .34, .18), (sea, .55, .24, .8),
        (gold, .92, .32, .1), (ink, 1.02, .29, .11)
    ):
        add(lock, 'box', color, 1.1, y, 0, w, h, w)
    add(lock, 'gem', gold, 1.1, 1.19, 0, .23, .32, .23)
    for y in (.37, .8):
        add(lock, 'box', ink, 0, y, 0, 3, .19, .16)
        for x in (.52, .72, .92):
            add(lock, 'box', coral, x, y, -.083, .11, .21, .025, -28)
        add(lock, 'ball', gold, 1.1, y, -.12, .11, .11, .07)
    add(lock, 'box', gold, .23, 1.04, -.16, .12, .4, .14)
    add(lock, 'box', gold, .16, 1.28, -.16, .12, .24, .14, 45)

    add(lock, 'box', gold, 0, 1.35, -.16, .23, .12, .14)
    add(lock, 'box', gold, 0, .6, -.18, .88, .72, .27)
    add(lock, 'box', coral, 0, .6, -.315, .76, .6, .05)
    add(lock, 'ball', ink, 0, .68, -.35, .24, .24, .05)
    add(lock, 'cone', ink, 0, .54, -.35, .19, .28, .055)

    return {'arch': arch, 'lock': lock}
