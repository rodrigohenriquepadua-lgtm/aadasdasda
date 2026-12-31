# Volkswagen Fusca brasileiro classico (referencia visual: modelos nacionais dos anos 1980).
# Carroceria arredondada, teto alto, para-lamas integrados e motor traseiro.
# Axes: x = direita, y = frente, z = cima; medidas em metros; apenas metade direita e modelada.
# Consulte CRAFT.md antes de alterar as linhas da carroceria.

from parts import *

# -----------------------------------------------------------------------------
# Cores e acabamento
# Valores RGB em espaco linear, conforme a convencao desta skill.
C = COLOURS
PAINT = (.58, .018, .012)       # vermelho vivo, sem chegar ao aspecto plastico
PAINT_TWO = (.58, .018, .012)   # mesma cor: carroceria monocromatica
SECOND = (.72, .72, .70)        # cromados e acabamentos metalicos
GLOW = C['amber']
FINISH = 'gloss', 'gloss', 'chrome'

# -----------------------------------------------------------------------------
# Dimensoes de referencia de um Fusca brasileiro.
# O ajuste final e feito por flush(); os centros dos eixos devem permanecer
# exatamente em +/- wheelbase/2.
SIZE = dict(
    length=3.86,
    width=1.55,
    height=1.50,
    wheelbase=2.40,
    clearance=.145,
    wheel=.61,
)

R = SIZE['wheel'] / 2
FRONT, REAR = 1.20, -1.20
WHEEL_X = .680
WHEELS = [
    (WHEEL_X, FRONT, R),
    (WHEEL_X, REAR, R),
]
LIMITS = {'triangles': 130000, 'wheel': 9000}

# -----------------------------------------------------------------------------
# Carroceria principal.
# A ordem das linhas e importante: teto, borda do teto, peitoril dos vidros,
# ombro dos para-lamas, lateral mais larga, soleira, saia e assoalho.
# As estacoes wing/axle/haunch mantem as curvas alinhadas sobre as rodas.
B = Body(
    stations={
        'nose': 1.925,
        'wing': 1.535,
        'axle': 1.200,
        'cowl': .680,
        'header': .105,
        'roofend': -.930,
        'rearaxle': -1.200,
        'deck': -1.405,
        'haunch': -1.565,
        'tail': -1.925,
    },
    lines=[
        # Centro: capo dianteiro, para-brisa, domo do teto e tampa traseira.
        line('middle', [
            ('nose', 0, .425),
            ('wing', 0, .615),
            ('axle', 0, .705),
            ('cowl!', 0, .895),
            ('header!', 0, 1.395, .075),
            (-.285, 0, 1.492),
            (-.610, 0, 1.478),
            ('roofend!', 0, 1.245, .055),
            ('rearaxle', 0, .965),
            ('deck!', 0, .895, .035),
            ('haunch', 0, .785),
            ('tail', 0, .570),
        ], r=.012, crown=.002),

        # Linha externa do teto e dos pilares. A cabina e estreita no alto.
        line('rail', [
            ('nose', .305, .430),
            ('wing', .405, .612),
            ('axle', .455, .700),
            ('cowl!', .505, .880),
            ('header!', .435, 1.365, .075),
            (-.285, .405, 1.470),
            (-.610, .395, 1.455),
            ('roofend!', .425, 1.220, .055),
            ('rearaxle', .515, .950),
            ('deck!', .555, .875, .035),
            ('haunch', .575, .765),
            ('tail', .365, .565),
        ], r=.018, crown=.004),

        # Base das janelas laterais e linha superior das portas.
        line('belt', [
            ('nose', .625, .415),
            ('wing', .690, .595),
            ('axle', .710, .690),
            ('cowl', .700, .855),
            (.300, .680, .905),
            (-.350, .675, .910),
            ('roofend', .640, .855),
            ('rearaxle', .690, .835),
            ('deck', .680, .790),
            ('haunch', .665, .715),
            ('tail', .585, .555),
        ], r=.020, crown=.006),

        # Ombro dos para-lamas: elevado sobre os pneus para deixar folga real.
        line('shoulder', [
            ('nose', .685, .395),
            ('wing', .765, .735),
            ('axle', .790, .785),
            ('cowl', .765, .850),
            (.300, .735, .875),
            (-.350, .735, .875),
            ('roofend', .735, .820),
            ('rearaxle', .795, .845),
            ('deck', .760, .755),
            ('haunch', .735, .690),
            ('tail', .635, .535),
        ], r=.040, crown=.014),

        # Linha de maior largura, com volume nos quatro cantos das rodas.
        line('crease', [
            ('nose', .665, .315),
            ('wing', .755, .455),
            ('axle', .780, .525),
            ('cowl', .765, .515),
            (.300, .760, .505),
            (-.350, .765, .505),
            ('roofend', .775, .510),
            ('rearaxle', .790, .535),
            ('deck', .775, .505),
            ('haunch', .750, .465),
            ('tail', .615, .405),
        ], r=.026, crown=.010),

        # Soleira inferior arredondada, sem saia esportiva.
        line('sill', [
            ('nose', .615, .205),
            ('wing', .680, .220),
            ('axle', .690, .225),
            ('cowl', .680, .225),
            (.300, .675, .225),
            (-.350, .680, .225),
            ('roofend', .690, .230),
            ('rearaxle', .700, .245),
            ('deck', .685, .265),
            ('haunch', .655, .295),
            ('tail', .555, .335),
        ], r=.014, crown=.002),

        line('skirt', [
            ('nose', .575, .145),
            ('wing', .630, .145),
            ('axle', .640, .145),
            (.450, .625, .145),
            (-.450, .630, .145),
            ('rearaxle', .645, .148),
            ('haunch', .610, .170),
            ('tail', .510, .245),
        ], r=.016, crown=0),

        line('floor', [
            ('nose', 0, .145),
            ('wing', 0, .145),
            ('axle', 0, .145),
            (.450, 0, .145),
            (-.450, 0, .145),
            ('rearaxle', 0, .148),
            ('haunch', 0, .170),
            ('tail', 0, .245),
        ], r=.010, crown=0),
    ],
    # Perfil arredondado da frente visto por cima e de lado.
    nose=dict(
        plan=[(0, 0), (.34, -.012), (.62, -.065, .035), (.82, -.205)],
        lean=[(.435, -.018), (.405, 0, .018), (.345, -.035, .012), (.245, -.045, .012), (.135, -.020)],
        until=1.30,
    ),
    # Cauda curta e arredondada: o motor fica sob a tampa traseira.
    tail=dict(
        plan=[(0, 0), (.36, .012), (.64, .055, .035), (.80, .205)],
        lean=[(.585, .012), (.555, 0, .018), (.490, .035, .012), (.370, .105, .012), (.205, .145)],
        until=-1.35,
    ),
)


# -----------------------------------------------------------------------------
# Componentes redondos montados sobre a superficie lateral.
def round_lamp(car, y, z, radius, lens, aim=0.72):
    """Farol/lanterna circular com aro metalico, borracha e lente convexa.

    aim positivo aponta para a frente; aim negativo aponta para a traseira.
    A funcao trabalha na metade direita e a skill espelha a outra metade.
    """
    S, N = car.side(np.array([y]), np.array([z]))
    p, normal = S[0], N[0]
    direction = unit(normal + Y_ * aim + UP * .08)
    base = p + normal * .004

    add(DARK, turned(base, direction, [
        (radius * 1.12, -.004),
        (radius * 1.12, .004),
        (radius * 1.03, .010),
        (radius * .94, .010),
    ], 48))
    add(METAL, turned(base + direction * .010, direction, [
        (radius * 1.00, -.001),
        (radius * 1.00, .004),
        (radius * .92, .009),
        (radius * .86, .009),
    ], 48))
    add(lens, turned(base + direction * .018, direction, [
        (radius * .86, 0),
        (radius * .82, .003),
        (radius * .66, .005),
        (radius * .25, .006),
        (0, .006),
    ], 48))


def bumper(car, end, until):
    """Parachoque classico cromado, acompanhando a frente/traseira e os cantos."""
    P, N = car.ring(end, 'crease', until, n=46, d=.018)
    profile = [
        (-.020, -.033), (.010, -.040), (.026, -.030),
        (.030, -.014), (.030, .014), (.026, .030),
        (.010, .040), (-.020, .033),
    ]
    add(METAL, sweep(P, N, UP, profile))


# -----------------------------------------------------------------------------
# Montagem da carroceria e dos detalhes.
def body():
    begin()
    car = Shell(B)

    # 1) Caixas de roda: arco circular classico e cavidade preta por dentro.
    for x, y, z, *_ in WHEELS:
        arch(car, y, z, R, gap=.055, deep=.48, lip=.013, trim=True)
        brake(y, x - .045, z, R=.175, mat=METAL)

    # 2) Vidros. O teto permanece pintado: somente para-brisa, vigia traseiro
    #    e vidros laterais sao recortados.
    windscreen(car, side=.034, foot=.028, head=.022)
    rear_window(car, side=.040, head=.028, foot=.028)
    side_window(
        car,
        front=((.565, .865), (.205, 1.300)),
        rear=((-0.735, .855), (-.835, 1.185)),
        split=-.435,
        top=.024,
        bottom=.018,
        lip=METAL,
        r=.0045,
    )
    wipers(car, foot=(.115, .635), tip=(.455, .405))
    rear_wiper(car, foot=(.03, -1.005), tip=(.36, -1.045))

    # 3) Farois nos para-lamas dianteiros e lanternas traseiras redondas.
    round_lamp(car, 1.505, .675, .103, HEAD, aim=.88)
    round_lamp(car, -1.690, .585, .083, TAIL, aim=-.82)
    # Pequena lente âmbar integrada ao conjunto traseiro.
    round_lamp(car, -1.665, .485, .034, AMBER, aim=-.82)

    # 4) Tampa dianteira: linha de abertura curta, acompanhando a curva do capo.
    bonnet(car, [
        (.535, .735),
        (.505, 1.145, .16),
        (.365, 1.635, .12),
        (.175, 1.865, .10),
        (0, 1.885),
    ])

    # 5) Tampa do motor traseiro, suas dobradicas aparentes e grelhas de ar.
    panel_line(car, [
        (0, -1.040),
        (.455, -1.095, .10),
        (.555, -1.600, .10),
        (.420, -1.805, .08),
        (0, -1.835),
    ], seen='top', w=.0028, lines=(1.02, 2.98))
    louvres(
        car,
        [(.135, -1.465), (.475, -1.465), (.495, -1.735), (.135, -1.735)],
        n=6,
        deep=.030,
        mat=FAN,
        seen='top',
        lip=PAINTED,
    )

    # 6) Porta unica por lado, com fechadura e puxador simples.
    door(car, [
        (.555, .855),
        (.545, .565, .12),
        (.455, .275, .08),
        (-.535, .275, .09),
        (-.715, .475, .10),
        (-.735, .845),
    ])
    handle(car, -.455, .785, w=.135, h=.026)
    disc(car, 1.705, .505, r=.048, mat=METAL, inner=PAINTED)

    # 7) Parachoques cromados dianteiro e traseiro, com cantos arredondados.
    bumper(car, 1, 1.485)
    bumper(car, -1, -1.485)

    # 8) Frisos metalicos inferiores, retrovisores discretos e acabamentos.
    side_skirt(
        car, -.780, .780,
        reach=.014,
        th=.009,
        mat=METAL,
        edge=METAL,
        fin=False,
    )
    mirror(car, .535, .695, reach=.105, rise_=.052,
           mat=PAINTED, arm=METAL, light=METAL, length=.115, w=.030, h=.020)

    # A carroceria permanece de uma cor. O assoalho fica escuro por done().
    car.done()
    flush(size=SIZE, axles=(FRONT, REAR))


def wheel():
    """Roda de aço clássica: pneu estreito, aro simples e calota central."""
    begin()
    wheel_pairs(
        R,
        half=.112,
        rim_r=.232,
        pairs=5,
        dish=.012,
        face=METAL,
        nut=METAL,
    )
    flush('wheel')
