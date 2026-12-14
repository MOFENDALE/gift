"""《雪夜归狮》原创短曲《隔河应一声》及拟音。运行：python home.py
需要 NumPy、带 libmp3lame 的 FFmpeg（FFMPEG 环境变量、PATH 或 imageio_ffmpeg）。
所有声音由下列音符、振子、定种噪声和空间响应生成；不读取采样或其他音乐。
供平安镇项目编辑、合片和发行，未引入第三方曲谱、录音、音色库或付费服务。
"""
from pathlib import Path
import os
import shutil
import subprocess

import numpy as np

SR = 48000
N = 12 * SR
OUT = Path(__file__).with_name('home.mp3')
rand = np.random.default_rng(20270205)
dry = np.zeros((N, 2))
send = np.zeros(N)


def seconds(duration):
    return np.arange(round(duration * SR)) / SR


def wave(cycles):
    return np.sin(2 * np.pi * cycles)


def rms(x):
    return np.sqrt(np.mean(x * x))


def grain(t, hz, width=.72):
    # 以八度控制频带；不用持续的白噪声冒充风雪。
    f = np.fft.rfftfreq(t.size, 1 / SR)
    shape = np.exp(-.5 * (np.log2(np.maximum(f, 1) / hz) / width) ** 2)
    x = np.fft.irfft(shape * np.fft.rfft(rand.normal(size=t.size)), n=t.size)
    return x / rms(x)


def put(at, x, db, pan=0, space=.16, attack=.003):
    """时间按片头秒数；推子 dB 以最响的 30ms 段为基准。负左正右，可用数组走位。"""
    start = round(at * SR)
    if not 0 <= start < N or np.max(np.abs(pan)) > 1:
        raise ValueError(f'Invalid time or pan at {at}s')
    t = seconds(x.size / SR)
    x = x * np.minimum(1, t / attack) * np.minimum(1, t[::-1] / .012)
    w = min(x.size, round(.030 * SR))
    power = np.cumsum(np.r_[0, x*x])
    x *= 10**(db/20) / np.sqrt(np.max(power[w:] - power[:-w]) / w)
    span = slice(start, start + x.size)
    n = min(x.size, N-start)
    dry[span, 0] += (x * np.sqrt(1 - pan))[:n]
    dry[span, 1] += (x * np.sqrt(1 + pan))[:n]
    send[span] += x[:n] * space


# D 宫五声；木箱的低频共鸣、邻弦共振和指腹松开的短擦声各自衰减。
D, E, Fs, A, B = 293.665, 329.628, 369.994, 440, 493.883


def pluck(at, hz, db, pan=0, decay=.34):
    t = seconds(4.7 * decay)
    p = hz * (t + .00036 * (1 - np.exp(-t/.033)))
    x = (wave(p) + .24*wave(1.0026*p)) * np.exp(-t/decay)
    for k, a, d in ((2.001,.55,.64), (3.004,.39,.43), (4.009,.16,.24), (5.021,.10,.14)):
        x += a * (wave(k*p + .08*k) + .18*wave(k*1.0026*p + .22)) * np.exp(-t/(d*decay))
    x += (.15*grain(t, 1460) + .26*wave(218*t) + .15*wave(397*t)) * np.exp(-t/.016)
    put(at, x, db, pan, .28, .004)


def breath(at, hz, duration, db):
    # 远处的气声在后半句才揉音，句尾不硬切。
    t = seconds(duration)
    p = hz*(t + .0011*np.exp(-t/.050)) + .035*wave(5.2*t)*np.minimum(1, t/.21)
    pipe = wave(p) + .21*wave(2*p) + .11*wave(3*p) + .041*grain(t, 1270)
    put(at, pipe * np.sin(np.pi*t/duration)**.72, db, -.24, .38)


def metal(at, hz, db, pan, decay):
    t = seconds(5*decay)
    p = hz*(t - .00042*np.exp(-t/.05))
    x = wave(p) + .41*wave(1.005*p)
    x += (.52*wave(1.61*p) + .30*wave(2.42*p) + .18*wave(3.77*p)) * np.exp(-t/(.59*decay))
    put(at, x*np.exp(-t/decay), db, pan, .45, .012)


def drum(at, db, far):
    t = seconds(.46)
    p = 102*t + .98*(1 - np.exp(-t/.031))
    skin = .53*wave(1.72*p) + .28*wave(2.18*p) + .22*wave(3.91*p)
    hit = skin*np.exp(-t/.072) + (.39-.22*far)*grain(t, 920)*np.exp(-t/.019)
    put(at, wave(p)*np.exp(-t/.091) + hit, db, -.18*far, .16+.42*far, .003+.006*far)


def silk(at, length, db, pan, hz):
    t = seconds(length)
    x = grain(t, hz) + .48*grain(t, hz*2.2, .52)
    put(at, x * np.sin(np.pi*t/length)**1.7, db, pan, .09)


def paw(at, db, pan):
    t = seconds(.22)
    pad = (wave(137*t + .54*(1-np.exp(-t/.014))) + .38*wave(281*t)) * np.exp(-t/.040)
    powder = (.66*grain(t, 490) + .37*grain(t, 1970)) * (.84+.16*wave(38*t))
    put(at, pad + powder*np.exp(-t/.053), db, pan, .11)


# 0–3  河湾。寺钟隔水传来，纸灯掠过，橹入水后才有细碎的回水。
t = seconds(12)
for pan in (-.79, .79):
    shore = .78*grain(t, 245) + .30*grain(t, 825) + .06*grain(t, 2530)
    distance = np.interp(t, [0, 1.3, 2.5, 3.6, 7, 9, 12], [.48, .83, 1, .42, .22, .29, .15])
    put(0, shore*distance*(1+.17*wave(.62*t+pan)), -45, pan, 0)
metal(.035, D/2, -28, -.36, .83)
t = seconds(.64)
silk(.16, .64, -35, .63-1.15*t/.64, 510)
for at, pan, db in [(1.06, .40, -30), (2.24, -.18, -32)]:
    t = seconds(.29)
    put(at, (wave(284*t-99*t*t) + .28*wave(590*t))*np.exp(-t/.068), db-3, pan)
    silk(at+.064, .54, db, pan, 568)
    for dt in (.34, .386, .46, .59, .621):
        t = seconds(.088)
        put(at+dt, wave(rand.uniform(690,1390)*(t+2.3*t*t))*np.exp(-t/.014), db-7, pan)

# 隔河发问：5 6 3 2，末音悬着。摇橹的空拍里听到管声。
pluck(.190, D/2, -23, -.19, .55)
pluck(.355, A/2, -28, -.13)
for at, note, db in [(.540,A,-19), (.916,B,-21), (1.101,Fs,-20), (1.68,E,-20)]:
    pluck(at, note, db, .13, .40)
pluck(1.61, A/2, -25, -.16, .48)
breath(2.04, B/2, .61, -25)
breath(2.55, A/2, .50, -26)
pluck(2.715, E, -25, .12)

# 3–6  鼓先远后近。原创过桥锣鼓，不套用传统鼓谱名；给牵衣留两次间隙。
for at, db, far in [(3,-27,1), (3.54,-26,.85), (3.735,-22,.74), (4.11,-24,.67),
                    (4.30,-26,.55), (4.45,-21,.45), (5.19,-23,.35), (5.38,-24,.29), (5.62,-19,.18)]:
    drum(at, db, far)
for at, db in [(3.024,-31), (3.75,-29), (4.46,-28), (5.634,-25)]:
    metal(at, 375, db, -.28, .21)
    t = seconds(.40)
    put(at+.009, grain(t, 2950, .51)*np.exp(-t/.082), db-8, -.26, .36)
for at, note, db in [(3.04,Fs,-23), (3.40,A,-25), (3.78,B,-22), (4.15,E,-25), (5.23,A/2,-25), (5.60,B/2,-23)]:
    pluck(at, note, db, .16, .23)
for i, at in enumerate([3.18, 3.58, 3.98, 4.36, 4.81, 5.24, 5.70]):
    paw(at, -35+i, -.30+.07*i)
silk(4.67, .165, -30, .52, 1340)
silk(4.913, .205, -32, .52, 1020)

# 6–9  软绣球过石缝，缝线的滚动逐渐放慢。耳、探爪、后脚送力、低扑。
t = seconds(.69)
roll = grain(t, 443) + .36*grain(t, 1460)
put(6, roll*(.55+.45*wave(19*t-9*t*t))*np.exp(-t/.39), -27, .68-.90*t, .10)
for at, db in [(6,-28), (6.126,-32), (6.304,-36)]:
    metal(at, 888, db, .40, .069)
silk(6.49, .103, -32, -.20, 2060)
pluck(6.555, B, -25, -.07, .14)
paw(6.817, -31, -.15)
pluck(6.865, E, -27, -.10, .095)
drum(7.035, -31, .66)
drum(7.248, -28, .57)
silk(7.20, .256, -35, -.18, 530)
paw(7.50, -28, -.18)
t = seconds(.358)
silk(7.51, .358, -27, -.33+1.61*t, 508)
# 只落掌，不给撞球声。雪屑、披挂略晚；扑空后的长停顿不塞笑声音效。
paw(7.93, -19, .08)
paw(7.977, -24, .25)
silk(8.006, .179, -33, .24, 1830)
silk(8.088, .218, -35, .32, 711)

# 9.15  门闩先响，木轴的摩擦声渐慢；9.40 狮子回头，来自动作的布声。
t = seconds(.23)
wood = wave(259*t) + .45*wave(520*t) + .49*grain(t, 986)
put(9.15, wood*np.exp(-t/.038), -25, .37)
t = seconds(.59)
p = 290*t - 81*t*t + .076*wave(8*t) + .024*wave(27*t)
creak = (wave(p) + .35*wave(2.03*p) + .30*grain(t, 582)) * (.78+.22*wave(26*t-13*t*t))
put(9.172, creak*np.sin(np.pi*t/.59)**.9, -29, .38, .27)
silk(9.4, .204, -31, -.14, 1480)

# 门内应答：同一个动机缩短，在眼睛亮起来时落回宫音。烟花在后景，不盖住弦尾。
pluck(9.433, D/2, -24, -.06, .63)
for at, note, db in [(9.51,A,-20), (9.83,B,-21), (9.998,Fs,-21), (10.46,E,-23), (10.80,D,-18)]:
    pluck(at, note, db, .16, .48)
breath(9.84, A/2, .96, -27)
breath(10.68, Fs, 1.18, -26)
pluck(10.767, D/2, -24, -.13, .61)
pluck(10.824, A/2, -27, -.28, .55)
metal(10.80, 2*D, -28, .19, .43)
t = seconds(.9)
bloom = grain(t, 91, .53) + .44*grain(t, 235) + .14*grain(t, 910)
put(11.03, bloom*np.exp(-t/.192), -25, -.38, .49, .013)
for at in 11.098 + rand.uniform(0, .48, 17):
    t = seconds(.084)
    put(at, grain(t, rand.uniform(910,3150))*np.exp(-t/.017), -37-17*(at-11.098), rand.uniform(-.84,.31))

# 两岸石墙的首反射不同，湿声按物体距离单独发送。回声越晚，高频越少。
t = seconds(1.6)
size = 1 << (N + len(t) - 2).bit_length()
reflections = np.fft.rfft(send, size)
for side, taps in enumerate([(.032,.079,.139), (.046,.066,.161)]):
    ir = (grain(t, 710, 1.28) + grain(t, 2350)*np.exp(-t/.145)) * np.exp(-t/.235)
    ir *= np.clip((t-.043)/.055, 0, 1)
    ir *= .31 / np.linalg.norm(ir)
    for dt, amplitude in zip(taps, (.49, .34, .19)):
        ir[round(dt * SR)] += amplitude
    dry[:, side] += np.fft.irfft(reflections * np.fft.rfft(ir, size), size)[:N]
fade = np.interp(seconds(12), [0, .032, 11.63, 11.97], [0,1,1,0])
master = 1.54 * dry * fade[:, None]


def render():
    ffmpeg = os.environ.get('FFMPEG') or shutil.which('ffmpeg')
    if not ffmpeg:
        import imageio_ffmpeg
        ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    ff = [ffmpeg, '-nostdin', '-v', 'error', '-xerror']
    # 编码到可回写时长的文件；校验通过才覆盖旧成片。
    tmp = OUT.with_suffix('.new.mp3')
    subprocess.run(ff + ['-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', 'pipe:0',
                         '-c:a', 'libmp3lame', '-b:a', '128k', tmp], input=master.astype('<f4').tobytes(), check=True)
    raw = subprocess.check_output(ff + ['-i', tmp, '-f', 'f32le', 'pipe:1'])
    audio = np.frombuffer(raw, '<f4').reshape(-1, 2)
    peak = 20*np.log10(np.abs(audio).max())
    print(f'{audio.shape}  {len(audio)/SR:.3f}s  peak {peak:.2f} dBFS  {tmp.stat().st_size} B')
    assert audio.shape == (N,2) and -12 < peak < -1.5
    mono = audio.mean(axis=1)
    assert rms(mono) > .82 * rms(audio)
    assert rms(mono[round(7.93*SR):8*SR]) > 8*rms(mono[round(8.5*SR):9*SR])
    # 检查经 MP3 编码再解码后各动作窗口的对齐，非只比文件头的时长。
    for at in (1.06, 3, 4.67, 6, 6.49, 6.817, 7.50, 7.93, 9.15, 9.40, 10.80, 11.03):
        i = round(at * SR)
        ref = master[i:i+3840].mean(axis=1)
        test = mono[i:i+len(ref)]
        similarity = np.mean(ref * test) / (rms(ref) * rms(test))
        print(f'{at:6.3f}s  mono RMS {20*np.log10(rms(test)):6.2f} dBFS  correlation {similarity:.4f}')
        assert similarity > .95, at
    # 防止改谱时整段拟音丢失/错拍而波形相关性仍通过。比较事件前后各 80ms 的特征频带。
    window = np.hanning(round(.08 * SR))
    freq = np.fft.rfftfreq(window.size, 1 / SR)
    for at, low, high in [(3,65,160), (6,700,1100), (7.50,100,220), (7.93,100,260),
                          (9.15,210,320), (9.40,2300,4700), (10.80,280,310), (11.03,40,125)]:
        i = round(at * SR)
        pair = mono[i-window.size:i+window.size].reshape(2, -1)
        bins = np.abs(np.fft.rfft(pair * window))**2
        before, after = bins[:, (freq >= low) & (freq < high)].sum(axis=1)
        assert after > 4*before, f'Check cue at {at}s: {low}-{high} Hz'
    tmp.replace(OUT)


if __name__ == '__main__':
    render()
