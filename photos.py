# Media manifest scraped from the existing Wix site.
# Each entry is the Wix filename fragment; the account prefix is 7dafb7_.

SHADOW = """852e5aa39f844d789892762e84d2b69f~mv2.jpg
459061f9240547958e168d225eb439f4~mv2.jpg
580dc79b14434e94b694685da9951a88~mv2.jpg
f4e43c15ce42426f981384d9c225a202~mv2.jpg
3dcb05572dac4efda06ef74255ed9952~mv2.jpg
081dbd3d96ed4a72ad9ccd923f02651c~mv2.jpg
c54e65de6fd242c987a2a6661b92b829~mv2.jpg
e59089a12d934af7be6559329d9b06fe~mv2.jpg
cd4b95b429934d98bf8c59cad79d8ad9~mv2.jpg
be86f018dc1241fca21d8ae7ae42f7d6~mv2.jpg
ab8d4d2897654437b7b34b9afdedffe1~mv2.jpg
c2425728f3d14d2b8e7671921291d82b~mv2.jpg
0a696f9029af4b7b8cfd7be5fd371b4c~mv2.jpg
daee257aaeb34d86b1129567e57f718b~mv2.jpg
c7688a76dddf4b75afce5a93051d061f~mv2.jpg
92d36cc844c04a7d886d231d4023c2e3~mv2.jpg
1bbef6849c0e4c9ba8a8cbd72b102129~mv2.jpg
eb3463e1ce2a47a190747053ead82765~mv2.jpg
beb876c835a84309a54e7e975d722a8e~mv2.jpg
ba139c0463464122aa72cb70712b5b4f~mv2.jpg
028ca6b76fc04cf9aaf734fa2c256a10~mv2.jpg
91ac657f621848ee8437d5540dc07921~mv2.jpg
13bff67e6a56454580e79fa71374427c~mv2.jpg
92fcb02da2904aea82161591d1f90178~mv2.jpeg
543aa7e441474d299123024a2979cd64~mv2.jpg
f42da967009549e9ab9f4c5e5e34bd1c~mv2.jpg
12ad2e67eee04925be2658b93826a003~mv2.jpg
930f11fc3ed548dabadcc4941e7e1395~mv2.jpg
316d198a29f046d3ad691e3b967508d0~mv2.jpg
400a7cb9fc684813ab035c9a438a02d8~mv2.jpg
5b81afeb57794ad4ad5aae6c4c11d4f0~mv2.jpg
4a67dba242da4a3194b84d5c9c172519~mv2.jpg
61b2da15272c4560913cb25a8fef25cd~mv2.jpg
3011004e52624a6db2aae43308d47f8d~mv2.jpg
e7728622d3964635a9747604d883c254~mv2.jpg
350a879d09464e02b95498494c2d4b08~mv2.jpeg
62e5d0e853d34471600c995a4968fb88~mv2.jpg
66875f4271e1fcd3894ec54f84eee3e2~mv2.jpg
cf44408f5a13f52975cf8ede0978d89f~mv2.jpg
6dc23aaa057fdb7e6d630a6d38810634~mv2.jpg
77feee5c82e32279f625e5030458ea93~mv2.jpg""".split()

# Aspect ratios measured from the live site (w x h), keyed by the id prefix.
SHADOW_AR = {
    "852e5a": (335, 499), "459061": (333, 499), "580dc7": (499, 333),
    "f4e43c": (500, 342), "3dcb05": (500, 333), "081dbd": (500, 333),
    "c54e65": (500, 333), "e59089": (499, 291), "cd4b95": (500, 333),
    "be86f0": (499, 333), "ab8d4d": (499, 333), "c24257": (499, 333),
    "0a696f": (500, 310), "daee25": (500, 302), "c7688a": (500, 333),
    "92d36c": (499, 333), "1bbef6": (499, 333), "eb3463": (500, 333),
    "beb876": (500, 482), "ba139c": (500, 333), "028ca6": (499, 333),
    "91ac65": (500, 338), "13bff6": (499, 333), "92fcb0": (356, 499),
    "543aa7": (500, 333), "f42da9": (500, 316), "12ad2e": (499, 333),
    "930f11": (500, 294), "316d19": (500, 334), "400a7c": (499, 260),
    "5b81af": (500, 306), "4a67db": (500, 297), "61b2da": (500, 345),
    "301100": (350, 500), "e77286": (385, 500), "350a87": (500, 333),
    "62e5d0": (500, 333),
    "66875f": (500, 333),
    "cf4440": (333, 500),
    "6dc23a": (500, 287),
    "77feee": (500, 345),
}

LIGHT = """c1858d4ef6b741ba9b716e1027a61439~mv2.jpg
d1a8794efbcc4cc59c32dd0e1624b540~mv2.jpg
b89b32ca64b646c386bca9cc9cd4c440~mv2.jpg
9ea739039ff043f3b65e17675c3e2845~mv2.jpg
9de32409cb2b4cf9b32731eaae2ea0b6~mv2.jpg
6ca7431d551044fea89a2b623acfd734~mv2.jpg
209c30df271d40b2a705140cababb24b~mv2.jpg
5b39c5ca09b24cfb8bf408877ad2869d~mv2.jpg
e10baac5271b490daaf3d31f5f1e7127~mv2.jpg
339f8d28ca764760856eab610ab711cb~mv2.jpg
ee5daf1919574d7dadb0651e616eba91~mv2.jpg
9b55e51cd17a4d39b39a1affbf70ee2b~mv2.jpg
ba1586b632484644a50be41d0cc7de8c~mv2.jpg
3c7d733d46af4183844c2f4564668a26~mv2.jpg
27cfa35854fb49168b0f9abbe0c6beaf~mv2.jpg
719e3e4725de4e4b81916c6db13f4f21~mv2.jpg
d9c92a7e601a425ca3ab74a6e669087c~mv2.jpg
29c0f4214a014abf8e0936e55c342fa0~mv2.jpg
d2c9f3b87aa84cea938dcee9ec2aa878~mv2.jpg
d99a877474a84de4bd25d31040be8dc6~mv2.jpg
49e39ca5ae2341ddbe58967290d8c396~mv2.jpg
4d8d0ab41ca54b3e886e2f1ab591cfe4~mv2.jpeg
7a308abdaa984c35aeb5fa94849ed509~mv2.jpg
3ffcbd4195644ee8b918b8b66dce4107~mv2.jpg""".split()


# Only the plates measured so far. A plate with no entry simply builds
# without a declared ratio, exactly as every Light plate did before.
LIGHT_AR = {}

MONOCHROME = """99cfbdae96ab4805b8a1b6f457069e85~mv2.jpg
de23d1d8a7c244ab8fb25778d23cd4ee~mv2.jpg
f0927eb68ced496f9b46be06df926ab4~mv2.jpg
570b5fc8b60e423e85b682f186a3aa4c~mv2.jpg
608160b5b6864c8ea943b48b42e4437e~mv2.jpg
40b97486859c4c6bb9c5a67268ec51a1~mv2.jpg
3fdda21b771146b0960e068c5f3e6575~mv2.jpg
27ca5c3782a24dae93c970c7805faf50~mv2.jpg
ce54af14aec14b4d8ca6ee00e0fab3ca~mv2.jpg
564393f6204d4046a70007648d7a3521~mv2.jpg
e113e722dad64fe29ae4762bcc238f25~mv2.jpg
02194d84a96848aba02b831e455b4dc2~mv2.jpg
4ae1615b099e41679aed23da7f362830~mv2.jpg
f88b8f5bf3b044bdaea02194688b61da~mv2.jpeg
ee14c1e079584613a2f8f09f334b753f~mv2.jpg
01432a12d61d472ba32a4a1c84e36e6e~mv2.jpg""".split()

BOOK = """260b061de3114c23b0a436b797618083~mv2.jpg
f1d1ad7a732347ec839f3e9de1549400~mv2.jpg
2e0e89168992428086e78326adfe90f6~mv2.jpg
3afde63dc7d04311acb14a5123ac915a~mv2.jpg
7f899515732a4b78a3ea0e8f361aedbd~mv2.jpg
c97b0e6c4e0843d5ac13bf238f009e1b~mv2.jpg""".split()

PORTRAIT = "326433a93bfc4ef4af64d7d95a637292~mv2.jpg"


# ---------------------------------------------------------------- studies
#
# A study is a project that draws on plates already published in a series.
# List the plates by their filename; the build finds which series holds each
# one and shows it with its real plate number, so no photograph is ever
# given a second identity. Adding a plate here does not move it.

# Two of these are published here and nowhere else — see STUDY_AR below.
ODONATA = """12ad2e67eee04925be2658b93826a003~mv2.jpg
930f11fc3ed548dabadcc4941e7e1395~mv2.jpg
62e5d0e853d34471600c995a4968fb88~mv2.jpg
66875f4271e1fcd3894ec54f84eee3e2~mv2.jpg
cf44408f5a13f52975cf8ede0978d89f~mv2.jpg
6dc23aaa057fdb7e6d630a6d38810634~mv2.jpg
77feee5c82e32279f625e5030458ea93~mv2.jpg
3c733e73ecf57a9cacf266d939e662b8~mv2.jpg
2d1682dfd609dd22dd2719ff2966f6aa~mv2.jpg""".split()


# A study normally borrows from a series, but it may also publish a plate
# outright — one that belongs to the project and to no series. Such a plate
# is numbered by the study itself, and its ratio is declared here rather
# than in a series list, because there is no series list to declare it in.
STUDY_AR = {
    "3c733e": (500, 333),
    "2d1682": (500, 333),
}


# ---------------------------------------------------------- golf courses
#
# Golf pour la biodiversité: the wildlife of the French courses carrying
# that label, photographed for the ffgolf over the summer of 2026 and shown
# at the Jardin des Plantes. These plates belong to the project and to no
# series, so the project numbers them itself. They run in the order of the
# presentation made for the exhibition, course by course, and each one is
# captioned with the course it was taken on and nothing else.
#
# Each file was renamed to a hash of its content on the way into ./images,
# like every other plate. The note beside it is what the picture is, so a
# plate can be found again in "Photo projet FFG/Photos finales".

# Each course and its plates, in the order they are shown. The course is
# printed under every plate it holds, where a series page names the series.
GOLF_COURSES = [
    ("Golf Barrière de Deauville", [
        "d6bf71705526e50c001cdfe0a777ab64.jpg",  # bourdon terrestre
        "e02e10a418092bf84722c0ddc434c3b6.jpg",  # abeille domestique
        "f0cd8bd27ac5a8139e38809805b416a9.jpg",  # myrtil
        "7278ce6315d09817087dd8d8b168dd18.jpg",  # guêpe en confrontation
        "36a1244a40dc909ce73f76d832d724b4.jpg",  # envol
        "3da166618d0dbe71dcd526e998c419e3.jpg",  # prédation
        "8a10ca0179d3dd7e0b534b8017eb8566.jpg",  # grande sauterelle verte
    ]),
    ("Golf de Saint-Julien", [
        "56bc7513afa3ce7227b8236a7bc133c1.jpg",  # piéride du chou
    ]),
    ("Golf des Yvelines", [
        "d51b2f17aa2d6dd1186a39566c688aeb.jpg",  # cohabitation
        "4725465a6d7f7e25d9691bbccbf8ee06.jpg",  # rendez-vous au départ du 11
        "65809302e4ff5b5fa3db0344075642e3.jpg",  # traversée
        "c0852d62ea3a72468d2d120ffe9aa51c.jpg",  # dans l'axe du drapeau
        "447db9bf9533d31fd4ec350ee9827afb.jpg",  # lumière du matin
        "344f71b7042b4986ade9f3efe412cdbd.jpg",  # lisière
        "2503d04796cdccf6ca7e5ae5fa86bf00.jpg",  # contre-fairway
        "213b065e4dd1b53ae80f1157307a19a6.jpg",  # camouflage
        "030125d784c89e6769264762b5b7b4da.jpg",  # cherchez le chevreuil
        "1b7e4c2818008a7af0d03a92b49a95cb.jpg",  # face à face
        "a523e55d8e98ad5779a5e7c7b2ae16bc.jpg",  # chevreau
        "74374992ae86770c97ade89a182a31d0.jpg",  # faisan de Colchide
        "3154f6da7026e97d13d80674603eed8f.jpg",  # cétoine dorée
        "0750db92a3f0d922d3b8d035d994c45d.jpg",  # abeille domestique
        "408f88f492a3489c3c7192de27823246.jpg",  # sympétrum
        "a091a7b1f727c4cfcc2363ab9a731520.jpg",  # orthétrum réticulé
    ]),
    ("Golf de Gap-Bayard", [
        "7646ff9a1f3fdda6acea50ef842b6cb6.jpg",  # aube alpine
        "dbcd38bc703175c25223db3f124a349d.jpg",  # fuligule morillon et sa nichée
        "f3527a6316863a0f4c37fc53a2388ade.jpg",  # émergence
        "c2520f0e7afaf481344225b5e16fa339.jpg",  # tipule
        "8d4846d8b2f73a05e6089204ed9b157a.jpg",  # demi-deuil
        "819857234cad8d1633da189bbb72b9dd.jpg",  # en famille
        "887feb1cb6f17c5f2f1fe55c3084626b.jpg",  # demoiselle bleue
    ]),
    ("Golf de Saint-Endréol", [
        "6624878d793dd960ba727c8462628a12.jpg",  # huppe fasciée
        "70a773e0e4a3f3501324ed82ae44f131.jpg",  # l'invisible cigale
        "2f4b66cef5fb88b14149a747f952adb6.jpg",  # flambé
        "1e5307cb6e265b96fcd6477e5256d73d.jpg",  # criquet spectateur
        "8b33f945c8a72716925790d591f53a19.jpg",  # salicaire et libellule
        "be7407201c84562694cee841b551f597.jpg",  # tandem
        "3245aa782c5e4f1a7459fe99d91086b4.jpg",  # reproduction
        "5c3ac8cc2f0c149667d507447906751c.jpg",  # citron lavande
        "1ce7c43cd38595512dbb20de3c2fc3be.jpg",  # mylabres
        "10bf6d78eba1f8d882aed9813b6627b4.jpg",  # au-dessus du parcours
        "d6eb872c34e5ae9aedc7ac958a73dbd1.jpg",  # vitrail
    ]),
    ("Golf de Sainte-Maxime", [
        "8e12af1c0153965f0fb5cad0e35331e2.jpg",  # graphosome d'Italie
    ]),
]

GOLF = [f for _course, files in GOLF_COURSES for f in files]
GOLF_COURSE = {f[:6]: course for course, files in GOLF_COURSES for f in files}

GOLF_AR = {
    "d6bf71": (5167, 3445),
    "e02e10": (5036, 3358),
    "f0cd8b": (6665, 4443),
    "7278ce": (4743, 3162),
    "36a124": (5337, 3558),
    "3da166": (6960, 4640),
    "8a10ca": (6960, 4640),
    "56bc75": (6960, 4640),
    "d51b2f": (6960, 4640),
    "472546": (6960, 4640),
    "658093": (6820, 4547),
    "c0852d": (4640, 6960),
    "447db9": (5489, 3659),
    "344f71": (6960, 4640),
    "2503d0": (5959, 3973),
    "213b06": (5782, 3873),
    "030125": (6960, 4640),
    "1b7e4c": (5111, 3407),
    "a523e5": (6960, 4640),
    "743749": (6960, 4640),
    "3154f6": (6597, 4398),
    "0750db": (6960, 4640),
    "408f88": (5585, 3723),
    "a091a7": (6960, 4640),
    "7646ff": (6960, 4640),
    "dbcd38": (6384, 3934),
    "f3527a": (6960, 4640),
    "c2520f": (6384, 4225),
    "8d4846": (6960, 4640),
    "819857": (6960, 4640),
    "887feb": (6655, 4437),
    "662487": (4558, 3039),
    "70a773": (4848, 3232),
    "2f4b66": (6418, 4279),
    "1e5307": (6507, 4338),
    "8b33f9": (6960, 4640),
    "be7407": (6441, 4294),
    "3245aa": (5358, 3572),
    "5c3ac8": (6960, 4640),
    "1ce7c4": (6232, 4155),
    "10bf6d": (6960, 4640),
    "d6eb87": (6960, 4640),
    "8e12af": (5950, 3967),
}

# The plate that stands for the project on the index and in link previews:
# a golfer crossing the fairway while a roe deer's antlers show in the grass,
# which is the whole project in one frame.
GOLF_COVER = "d51b2f17aa2d6dd1186a39566c688aeb.jpg"

# What the project is called. It lives here rather than in build.py because
# the shop sells these photographs too, and names the series they come from.
GOLF_TITLE = "Golf pour la biodiversité"


# ---------------------------------------------------------------- species
#
# Which animal group each plate belongs to, keyed by the same six-character
# id prefix used by the aspect ratios and the captions — so reordering a
# series never detaches a plate from its group.
#
# This is used for one thing only: grouping the small index at the top of a
# series page. It never reorders the plates themselves, never renumbers
# them, and never moves a photograph between series. A plate with no entry
# here still builds; it simply sits under "Other" in a grouped index.
#
# Valid groups are the keys of GROUPS below.

SPECIES = {
    # --- Shadow
    "852e5a": "birds", "459061": "birds", "580dc7": "birds",
    "f4e43c": "birds", "3dcb05": "birds", "081dbd": "birds",
    "c54e65": "birds", "e59089": "birds", "cd4b95": "birds",
    "be86f0": "birds", "ab8d4d": "birds", "c24257": "birds",
    "0a696f": "birds", "daee25": "birds", "c7688a": "birds",
    "92d36c": "birds", "1bbef6": "birds", "eb3463": "birds",
    "beb876": "mammals", "ba139c": "mammals", "028ca6": "mammals",
    "91ac65": "birds", "13bff6": "birds", "92fcb0": "birds",
    "543aa7": "birds",
    "f42da9": "arthropods", "12ad2e": "arthropods", "930f11": "arthropods",
    "316d19": "birds",
    "400a7c": "reptiles", "5b81af": "reptiles", "4a67db": "reptiles",
    "61b2da": "arthropods", "301100": "arthropods", "e77286": "arthropods",
    "350a87": "birds",
    "62e5d0": "arthropods", "66875f": "arthropods", "cf4440": "arthropods",
    "6dc23a": "arthropods", "77feee": "arthropods",

    # --- Light
    "c1858d": "birds", "d1a879": "birds", "b89b32": "birds",
    "9ea739": "birds", "9de324": "birds", "6ca743": "birds",
    "209c30": "birds", "5b39c5": "birds", "e10baa": "birds",
    "339f8d": "birds", "ee5daf": "birds", "9b55e5": "birds",
    "ba1586": "birds", "3c7d73": "birds", "27cfa3": "birds",
    "719e3e": "birds", "d9c92a": "birds", "29c0f4": "birds",
    "d2c9f3": "birds", "d99a87": "birds", "49e39c": "birds",
    "4d8d0a": "birds",
    "7a308a": "reptiles",
    "3ffcbd": "mammals",

    # --- Monochrome
    "99cfbd": "birds", "de23d1": "birds", "f0927e": "birds",
    "570b5f": "birds", "608160": "birds", "40b974": "birds",
    "3fdda2": "birds", "27ca5c": "birds", "ce54af": "birds",
    "564393": "birds", "e113e7": "birds", "02194d": "birds",
    "4ae161": "birds", "f88b8f": "birds",
    "ee14c1": "mammals",
    "01432a": "other",   # a bare branch — no animal at all
}

# The order groups appear in, and what they are called on the page. A group
# may gather more than one key: mammals and reptiles are each too few to
# stand alone, and a heading over three pictures is not a classification.
# Split them back out by giving each its own line once there are enough.
GROUPS = [
    ("birds", "Birds"),
    ("arthropods", "Arthropods"),
    (("mammals", "reptiles"), "Mammals & reptiles"),
    ("other", "Other"),
]
