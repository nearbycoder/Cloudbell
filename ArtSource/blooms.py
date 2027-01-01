def models():
    from math import cos, radians, sin

    flowers = {}
    pearl = '#FFF8D9'
    brass = '#FFBE38'
    for kind, tilt in [('coral', 29), ('azure', 35), ('honey', 23)]:
        parts = flowers[kind] = []
        parts.append(['tube', '#178865', 0, .263, 0, .061, .526, .061, 0, 0, 0])

        # Alternate the leaves around the stem, with taller blades on the lily.
        leaves = [(68, 60, .13, '#33BD72'), (242, 47, .21, '#89D942'),
                  (160, 65, .065, '#16AA7C')]
        for yaw, spread, root, green in leaves:
            long_leaf = kind == 'honey'
            length = .45 if long_leaf else .39
            pitch = spread - 15 if long_leaf else spread
            reach = .44 * length * sin(radians(pitch))
            parts.append(['ball' if kind == 'coral' else 'gem', green,
                          reach * sin(radians(yaw)), root + .44 * length * cos(radians(pitch)),
                          reach * cos(radians(yaw)), .145 if long_leaf else .19,
                          length, .078, pitch, yaw, 0])

        # Work in a tilted frame with its origin at the bell's lip.
        c, s = cos(radians(tilt)), sin(radians(tilt))

        def bloom(shape, color, h, width, height, x=0, z=0, depth=None, rx=0, rz=0):
            parts.append([shape, color, x, .70 + h*c + z*s, -(h+.17)*s + z*c,
                          width, height, depth or width, rx-tilt, 0, rz])

        bloom('ball', '#64C635', -.222, .176, .151)
        if kind == 'honey':
            bloom('ball', '#FF9421', -.139, .222, .222)
            bloom('cone', '#FFCC16', -.13, .459, .27, rx=180)
            bloom('tube', '#FFF175', 0, .49, .049)
            bloom('tube', '#F17419', .023, .368, .016)
            for x, z, tip in [(-.099, -.022, .139), (.094, -.017, .121), (0, .044, .177)]:
                bloom('tube', '#FFC337', tip/2, .024, tip, x, z)
                bloom('ball', pearl, tip, .092, .092, x, z)
            continue

        blue = kind == 'azure'
        if blue:
            bloom('cone', '#1669E6', -.13, .414, .27, rx=180)
        else:
            bloom('ball', '#DF2346', -.105, .444, .315)

        # Lay each petal's long axis in the plane of the mouth.
        for i in range(5):
            angle = 72*i
            radius = .207 if blue else .211
            x, z = -radius*sin(radians(angle)), radius*cos(radians(angle))
            if blue:
                bloom('gem', '#27BDFF', -.007, .178, .268, x, z, .115, 90, angle)
            else:
                bloom('ball', '#FE4D47', -.012, .275, .23, x, z, .149, 74, angle)
                bloom('gem', '#FF9464', .04, .163, .135, x*1.24, z*1.24, .069, 80, angle)

        bloom('tube', '#6FFFF2' if blue else '#FFCF62', .028, .405, .055)
        bloom('tube', '#1144A4' if blue else '#AE2846', .055, .331, .019)
        bloom('tube', brass, .115, .051, .124)
        bloom('ball', '#FFCA2C', .18, .15, .133)
        bloom('gem', pearl, .201, .104, .143)
    return flowers
