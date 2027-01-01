def models():
    bee = []
    ink, teal, gold = '#10344B', '#12BCB5', '#FFB525'
    brass, cream, coral = '#DF8524', '#FFF1CC', '#FF5146'

    def add(shape, color, x, y, z, w, h, d, rx=0, ry=0, rz=0):
        bee.append([shape, color, x, y, z, w, h, d, rx, ry, rz])

    # Overlapping enamel segments taper toward the sting.
    for color, z, w, depth in (
        (ink, .014, .478, .32), (gold, .121, .502, .32),
        (ink, .222, .467, .30), (gold, .301, .38, .29)
    ):
        add('ball', color, 0, -.019, z, w, w*.92, depth)
    add('cone', ink, 0, -.019, .462, .14, .158, .14, 90)
    add('ball', gold, 0, .005, -.175, .506, .472, .382)
    add('ball', cream, 0, -.008, -.292, .445, .365, .19)

    # The post doubles as the shared edge of the two open key loops.
    add('box', brass, 0, .289, .13, .034, .23, .046)
    for side in (-1, 1):
        for x, dy, angle, depth in (
            (.032, .055, 30, .043), (.096, .055, -30, .04),
            (.128, 0, 90, .043), (.096, -.055, 30, .04),
            (.032, -.055, -30, .043)
        ):
            add('box', gold, side*x, .368+dy, .13, .083, .031, depth,
                0, 0, side*angle)

        # Brass eye bezels and little reflected dots of sunlight.
        add('ball', brass, side*.099, .008, -.363, .134, .153, .068)
        add('ball', ink, side*.099, .008, -.378, .113, .132, .076)
        add('ball', '#FFFFFF', side*.099-.015, .034, -.411, .033, .035, .018)
        add('ball', '#FF8065', side*.148, -.058, -.354, .064, .035, .037)
        add('box', ink, side*.017, -.058, -.384, .04, .014, .016,
            0, 0, side*23)
        add('tube', ink, side*.122, .229, -.165, .024, .154, .024,
            0, 0, -side*28)
        add('ball', coral, side*.158, .297, -.165, .068, .068, .068)

        # Twin wing-mounted propellers.
        x = side*.424
        add('ball', teal, side*.29, .094, .026, .368, .084, .213,
            0, 0, side*24)
        add('tube', ink, x, .157, .026, .13, .131, .13)
        add('tube', gold, x, .201, .026, .143, .046, .143)
        add('tube', brass, x, .243, .026, .036, .061, .036)
        add('box', cream, x, .273, .026, .352, .021, .062, side*20)
        add('ball', coral, x, .277, .026, .077, .065, .077)

    # A slung leather pouch overflowing with pollen.
    add('box', '#944127', .09, -.274, -.119, .292, .178, .151)
    add('box', coral, .09, -.249, -.198, .302, .095, .026)
    add('tube', gold, .09, -.289, -.217, .052, .022, .052, 90)
    add('box', '#944127', .214, -.17, -.14, .028, .189, .052, 0, 0, -15)
    add('gem', '#FFE752', .203, -.165, -.104, .125, .14, .122)
    add('gem', gold, .241, -.193, -.152, .081, .092, .081)
    add('gem', '#FFF47B', .278, -.122, -.165, .048, .063, .048)
    add('gem', '#FFCA25', .31, -.053, -.175, .025, .04, .025)
    return {'bee': bee}
