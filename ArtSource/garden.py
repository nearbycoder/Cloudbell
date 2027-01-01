def models():
    from math import cos, radians, sin

    deep = '#126068'
    jade = '#129785'
    sea = '#32C39C'
    mint = '#75DC98'
    lime = '#BADC69'

    def leaf(color, x, z, length, width, tilt, yaw):
        # The long axis grows from the root, with the broad face toward the sky.
        reach = length * sin(radians(tilt)) / 2
        return ['gem', color,
                x + reach * cos(radians(yaw)),
                length * cos(radians(tilt)) / 2 - .01,
                z - reach * sin(radians(yaw)),
                width * .42, length, width, 0, yaw, -tilt]

    tuft = [
        leaf(jade, -.09, .02, .30, .085, 46, 169),
        leaf(mint, -.055, -.04, .38, .10, 13, 215),
        leaf(sea, .015, .055, .45, .11, 22, -28),
        leaf(lime, .045, -.06, .31, .09, 40, 43),
        leaf(jade, .10, .01, .26, .08, 57, -8),
    ]

    daisy = []
    for x, y, z, scale, pitch, yaw, lean in [
        (-.16, .428, .045, 1, 51, 22, 8),
        (.16, .302, -.055, .79, 63, -32, 13),
    ]:
        half_drift = y * sin(radians(lean)) / (2 * cos(radians(lean)))
        daisy.append(['tube', jade, x - half_drift, y / 2, z,
                      .032, y / cos(radians(lean)) + .012, .032, 0, 0, -lean])
        # Three opposing petal pairs sharing a tilted flower disk.
        for roll in (0, 60, 120):
            daisy.append(['ball', '#FFF6DA', x, y, z,
                          .309 * scale, .102 * scale, .056 * scale, pitch, yaw, roll])
        offset = .036 * scale
        forward = offset * cos(radians(pitch))
        daisy.append(['ball', '#FFB32E',
                      x - forward * sin(radians(yaw)), y + offset * sin(radians(pitch)),
                      z - forward * cos(radians(yaw)),
                      .115 * scale, .115 * scale, .085 * scale, pitch, yaw, 0])
    daisy.extend([
        leaf(sea, -.205, .045, .32, .134, 59, 18),
        leaf(mint, .085, -.055, .27, .126, 52, -19),
    ])

    stones = [
        ['ball', '#38596A', -.095, .083, .056, .564, .365, .42, 6, -14, 8],
        ['ball', jade, -.081, .216, .082, .438, .144, .336, 6, -14, 8],
        ['ball', lime, -.165, .244, .018, .174, .081, .156, 9, -14, 13],
        ['ball', '#61808B', .211, .045, -.015, .359, .243, .32, 0, 32, -12],
        ['ball', sea, .24, .13, .02, .235, .092, .204, -7, 32, -12],
        ['ball', '#789698', -.27, .031, -.155, .258, .167, .184, 0, 27, 6],
        ['ball', '#476879', -.045, .018, -.196, .154, .112, .13, 0, -8, 5],
    ]

    fern = [
        leaf(deep, 0, 0, .46, .238, 73, 5),
        leaf(jade, 0, 0, .422, .223, 68, 64),
        leaf(deep, 0, 0, .43, .246, 72, 122),
        leaf(sea, 0, 0, .465, .228, 65, 184),
        leaf(jade, 0, 0, .424, .233, 67, 242),
        leaf(deep, 0, 0, .404, .236, 75, 304),
        leaf(sea, 0, 0, .479, .212, 43, 33),
        leaf(mint, 0, 0, .418, .202, 46, 147),
        leaf(jade, 0, 0, .524, .241, 38, 229),
        leaf(sea, 0, 0, .45, .204, 49, 311),
        leaf(lime, 0, 0, .548, .173, 16, -17),
        leaf(mint, 0, 0, .452, .156, 20, 101),
    ]
    return {'tuft': tuft, 'daisy': daisy, 'stones': stones, 'fern': fern}
