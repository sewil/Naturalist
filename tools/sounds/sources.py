"""Recordings the animal sounds are made from, and how each sound is cut from them.

Every source is public domain or CC0, and build.py checks that again when it downloads it:

- bsb:<id>      BigSoundBank (Joseph Sardin), https://bigsoundbank.com, released under CC0. The page must say so.
- commons:<f>   Wikimedia Commons files whose licence there is "Public domain" or "CC0": recordings by the US Fish and
                Wildlife Service and by Yellowstone National Park (NPS & MSU Acoustic Atlas), both works of the US
                government, and one CC0 elephant recording.

Like Minecraft's own animal sounds, most are real recordings of the animal itself, and the rest are recordings of a
related animal made to fit by changing their pitch (as the hoglin is a pig made bigger): see "stand-ins" below.
"""

SOURCES = {
    # BigSoundBank: page slug -> CC0 recording
    'bsb:1667': 'robin-1-s1667.html',
    'bsb:1668': 'robin-2-s1668.html',
    'bsb:1669': 'robin-3-s1669.html',
    'bsb:1670': 'robin-4-s1670.html',
    'bsb:3453': 'eurasian-jay-1-s3453.html',
    'bsb:3454': 'eurasian-jay-2-s3454.html',
    'bsb:3474': 'common-blackbird-2-s3474.html',
    'bsb:3476': 'common-blackbird-3-s3476.html',
    'bsb:3478': 'common-blackbird-5-s3478.html',
    'bsb:3466': 'eurasian-blackcap-1-s3466.html',
    'bsb:0692': 'young-bird-s0692.html',
    'bsb:0276': 'ducks-s0276.html',
    'bsb:3617': 'sika-deer-rut-call-1-s3617.html',
    'bsb:3618': 'sika-deer-rut-call-2-s3618.html',
    'bsb:1378': 'young-goat-1-s1378.html',
    'bsb:1379': 'young-goat-2-s1379.html',
    'bsb:0279': 'bleating-goat-1-s0279.html',
    'bsb:1658': 'grumpy-pig-1-s1658.html',
    'bsb:1659': 'grumpy-pig-2-s1659.html',
    'bsb:1549': 'donkey-braying-1-s1549.html',
    'bsb:1550': 'donkey-braying-2-s1550.html',
    'bsb:1551': 'donkey-braying-3-s1551.html',
    'bsb:0285': 'breath-of-a-horse-1-s0285.html',
    'bsb:0286': 'breath-of-a-horse-2-s0286.html',
    'bsb:0287': 'breath-horse-3-s0287.html',
    'bsb:0284': 'neighing-of-a-horse-1-s0284.html',
    'bsb:0859': 'neighing-horse-2-s0859.html',
    'bsb:1881': 'cat-roar-1-s1881.html',
    'bsb:1882': 'cat-roar-2-s1882.html',
    'bsb:1885': 'growling-cat-1-s1885.html',
    'bsb:1886': 'growling-cat-2-s1886.html',
    'bsb:0546': 'cow-moos-s0546.html',
    'bsb:2382': 'cow-moos-2-s2382.html',
    'bsb:1763': 'tawny-owl-1-s1763.html',
    'bsb:1764': 'tawny-owl-2-s1764.html',
    'bsb:2764': 'crow-1-s2764.html',
    'bsb:3461': 'carrion-crow-1-s3461.html',
    'bsb:1833': 'flying-melolonthinae-s1833.html',
    'bsb:0819': 'one-frog-s0819.html',
    'bsb:2450': 'dog-singing-1-s2450.html',
    'bsb:1544': 'dogs-barking-and-crying-1-s1544.html',
    'bsb:1040': 'hen-scared-s1040.html',
    # Wikimedia Commons: file name -> public domain or CC0 recording
    'commons:bellow': 'Alligatorbellow1.ogg',
    'commons:bellow2': '27alligator2bellow.ogg',
    'commons:hiss': 'Alligatorhiss.ogg',
    'commons:rattle': 'Rattlesnake.ogg',
    'commons:elk': 'Elkbellow.ogg',
    'commons:goldfinch': 'Goldfinch.ogg',
    'commons:storks': 'Baby Wood Storks (Mycteria americana).ogg',
    'commons:grizzly_roar': 'Yellowstone sound library - Grizzly Bears Roar - 001.mp3',
    'commons:grizzly_voice': 'Yellowstone sound library - Grizzly Bear vocalizations - 001.mp3',
    'commons:grizzly_eat': 'Yellowstone sound library - Grizzly Bear Eating - 001.mp3',
    'commons:grizzly_eat2': 'Yellowstone sound library - Grizzly Bear Eating - 002.mp3',
    'commons:trumpet': 'Elephant voice - trumpeting.ogg',
}

# Authors that Commons doesn't fill in: these files are marked PD-USGov-FWS there.
AUTHORS = {k: 'U.S. Fish and Wildlife Service' for k in
           ('commons:bellow', 'commons:bellow2', 'commons:elk', 'commons:goldfinch', 'commons:hiss', 'commons:rattle')}


def cut(src, k=3, pitch=1.0, gain=0.0, min_len=0.15, max_len=2.5, gap=0.12, highpass=60, span=None, fade=0.08):
    """k pieces cut from src where the animal is loudest, played at pitch (2 = an octave up, and twice as fast)."""
    return dict(src=src, k=k, pitch=pitch, gain=gain, min_len=min_len, max_len=max_len, gap=gap, highpass=highpass,
                span=span, fade=fade)


# Event -> pieces. Events left out keep their vanilla sound (eggs, buckets, flops, steps, eating, the firefly, ...).
RECIPES = {
    # bear: Yellowstone grizzlies
    'bear_ambient': [cut('commons:grizzly_voice', k=4, gap=0.4, min_len=0.6, max_len=2.5)],
    'bear_ambient_baby': [cut('commons:grizzly_voice', k=3, pitch=1.7, gap=0.4, min_len=0.6, max_len=1.5)],
    'bear_hurt': [cut('commons:grizzly_roar', k=3, max_len=1.2)],
    'bear_hurt_baby': [cut('commons:grizzly_roar', k=3, pitch=1.7, max_len=0.9)],
    'bear_death': [cut('commons:grizzly_roar', k=2, pitch=0.9, max_len=2.5)],
    'bear_eat': [cut('commons:grizzly_eat', k=2, min_len=0.3, max_len=1.0), cut('commons:grizzly_eat2', k=2, max_len=1.0)],
    'bear_sniff': [cut('bsb:0286', k=3, pitch=0.85, max_len=0.8)],
    'bear_sleep': [cut('bsb:0285', k=2, pitch=0.7, gain=-6, max_len=2.5)],
    # deer: sika deer and elk calls; fawns are young goats, a little higher
    'deer_ambient': [cut('bsb:3617', k=2, max_len=2.5), cut('bsb:3618', k=1, max_len=2.5), cut('commons:elk', k=1, max_len=3.0)],
    'deer_hurt': [cut('bsb:0279', k=3, pitch=1.25, max_len=0.6)],
    'deer_ambient_baby': [cut('bsb:1378', k=2, pitch=1.15, max_len=1.0), cut('bsb:1379', k=2, pitch=1.15, max_len=1.0)],
    'deer_hurt_baby': [cut('bsb:1378', k=2, pitch=1.4, max_len=0.5)],
    # boar: a grumpy pig
    'boar_ambient': [cut('bsb:1658', k=3, pitch=0.9, max_len=1.5), cut('bsb:1659', k=2, pitch=0.9, max_len=1.5)],
    'boar_hurt': [cut('bsb:1659', k=3, pitch=1.05, max_len=0.5)],
    'boar_death': [cut('bsb:1658', k=2, pitch=0.85, max_len=1.8)],
    # zebra: donkey and horse
    'zebra_ambient': [cut('bsb:1549', k=1, pitch=1.25, max_len=2.5), cut('bsb:1550', k=1, pitch=1.25, max_len=2.5),
                      cut('bsb:1551', k=1, pitch=1.25, max_len=2.5)],
    'zebra_hurt': [cut('bsb:0284', k=2, pitch=1.3, max_len=0.6), cut('bsb:0859', k=1, pitch=1.3, max_len=0.6)],
    'zebra_death': [cut('bsb:1550', k=1, pitch=1.05, max_len=2.5)],
    'zebra_angry': [cut('bsb:0284', k=1, pitch=1.15, max_len=2.0), cut('bsb:0859', k=1, pitch=1.15, max_len=2.0)],
    'zebra_breathe': [cut('bsb:0285', k=2, max_len=1.2), cut('bsb:0287', k=1, max_len=1.2)],
    # birds
    'bird_ambient_robin': [cut('bsb:1667', k=1), cut('bsb:1668', k=1), cut('bsb:1669', k=1), cut('bsb:1670', k=1)],
    'bird_ambient_bluejay': [cut('bsb:3453', k=2, max_len=1.5, highpass=300), cut('bsb:3454', k=2, max_len=1.5, highpass=300)],
    'bird_ambient_cardinal': [cut('bsb:3474', k=1, highpass=300), cut('bsb:3476', k=1, highpass=300), cut('bsb:3478', k=1, highpass=300)],
    'bird_ambient_canary': [cut('commons:goldfinch', k=3, highpass=500), cut('bsb:3466', k=1, highpass=500)],
    'bird_hurt': [cut('bsb:0692', k=3, max_len=0.4, highpass=500)],
    'bird_death': [cut('bsb:0692', k=2, pitch=0.9, max_len=0.7, highpass=500)],
    # duck
    'duck_ambient': [cut('bsb:0276', k=4, max_len=1.2)],
    'duck_hurt': [cut('bsb:0276', k=3, pitch=1.15, max_len=0.5)],
    'duck_death': [cut('bsb:0276', k=2, pitch=0.9, max_len=1.0)],
    'rubber_ducky_ambient': [cut('bsb:0276', k=3, pitch=1.6, max_len=0.6)],
    'rubber_ducky_hurt': [cut('bsb:0276', k=2, pitch=1.8, max_len=0.4)],
    'rubber_ducky_death': [cut('bsb:0276', k=1, pitch=1.4, max_len=0.8)],
    # alligator: US Fish and Wildlife recordings; hatchlings chirp like a small frog
    'alligator_ambient': [cut('commons:bellow', k=2, max_len=3.0), cut('commons:bellow2', k=2, max_len=3.0)],
    'alligator_ambient_baby': [cut('bsb:0819', k=3, pitch=1.4, max_len=0.6)],
    'alligator_hurt': [cut('commons:hiss', k=3, max_len=1.0)],
    'alligator_death': [cut('commons:bellow', k=1, pitch=0.85, max_len=3.0)],
    # snake: the alligator's hiss made smaller, and a real rattlesnake
    'snake_hiss': [cut('commons:hiss', k=3, pitch=1.35, max_len=1.2, highpass=400)],
    'snake_hurt': [cut('commons:hiss', k=2, pitch=1.6, max_len=0.5, highpass=400)],
    'snake_rattle': [cut('commons:rattle', k=2, max_len=2.5, gap=0.4)],
    # elephant: a real trumpet; its rumble is a cow moo two octaves down
    'elephant_ambient': [cut('commons:trumpet', k=1, max_len=2.0), cut('commons:trumpet', k=1, pitch=0.9, max_len=2.0),
                         cut('bsb:0546', k=2, pitch=0.5, max_len=1.6)],
    'elephant_hurt': [cut('commons:trumpet', k=1, pitch=1.1, max_len=1.2), cut('commons:trumpet', k=1, pitch=1.2, max_len=1.0)],
    # stand-ins: no public-domain recordings of these animals exist, so related sounds are made to fit
    'lion_ambient': [cut('bsb:1885', k=2, pitch=0.55, max_len=2.0), cut('bsb:1886', k=1, pitch=0.55, max_len=2.0)],
    'lion_hurt': [cut('bsb:1881', k=2, pitch=0.6, max_len=0.8), cut('bsb:1882', k=1, pitch=0.6, max_len=0.8)],
    'lion_roar': [cut('bsb:0546', k=1, pitch=0.7, max_len=2.5), cut('bsb:2382', k=1, pitch=0.7, max_len=2.5)],
    'hippo_ambient': [cut('bsb:1658', k=3, pitch=0.55, max_len=2.0)],
    'hippo_hurt': [cut('bsb:1659', k=2, pitch=0.65, max_len=1.0)],
    'rhino_ambient': [cut('bsb:0286', k=2, pitch=0.65, max_len=1.2), cut('bsb:0287', k=1, pitch=0.65, max_len=1.2)],
    'rhino_ambient_baby': [cut('bsb:0286', k=2, pitch=0.95, max_len=0.8)],
    'giraffe_ambient': [cut('bsb:0287', k=2, pitch=1.1, gain=-4, max_len=1.0)],
    'hyena_ambient': [cut('bsb:2450', k=3, pitch=1.3, max_len=1.5)],
    'hyena_hurt': [cut('bsb:1544', k=3, pitch=1.15, max_len=0.5)],
    'ostrich_ambient': [cut('bsb:1763', k=2, pitch=0.5, max_len=2.0), cut('bsb:1764', k=1, pitch=0.5, max_len=2.0)],
    'ostrich_hurt': [cut('bsb:1040', k=2, pitch=0.6, max_len=0.6)],
    'ostrich_death': [cut('bsb:1040', k=1, pitch=0.5, max_len=1.2)],
    'vulture_ambient': [cut('commons:storks', k=3, pitch=0.8, max_len=1.5)],
    'vulture_hurt': [cut('bsb:2764', k=2, pitch=0.75, max_len=0.6), cut('bsb:3461', k=1, pitch=0.75, max_len=0.6)],
    'vulture_death': [cut('bsb:3461', k=1, pitch=0.65, max_len=1.2)],
    'dragonfly_loop': [cut('bsb:1833', k=1, pitch=1.3, min_len=1.0, max_len=2.0, gap=0.5, fade=0.01)],
}
