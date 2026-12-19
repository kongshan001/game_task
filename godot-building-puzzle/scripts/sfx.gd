extends Node
# 《屿光拼筑》音效：全部代码合成（AudioStreamWAV / 16-bit / 22050Hz / 单声道），零外部音频文件。
# 短促反馈：点击、选块、旋转、吸附、完美归位、自由摆放、非法、撤销、重置、完工、下一屿。

const SR := 22050

var _players: Array[AudioStreamPlayer] = []
var _streams: Dictionary = {}
var _idx: int = 0
var muted := false


func _ready() -> void:
	for i in 8:
		var p := AudioStreamPlayer.new()
		p.volume_db = -7.0
		add_child(p)
		_players.append(p)
	_build()


func _wav_from(samples: PackedFloat32Array, loop: bool = false) -> AudioStreamWAV:
	var data := PackedByteArray()
	data.resize(samples.size() * 2)
	for i in samples.size():
		data.encode_s16(i * 2, int(clampf(samples[i], -1.0, 1.0) * 30000.0))
	var w := AudioStreamWAV.new()
	w.format = AudioStreamWAV.FORMAT_16_BITS
	w.mix_rate = SR
	w.stereo = false
	w.data = data
	if loop:
		w.loop_mode = AudioStreamWAV.LOOP_FORWARD
		w.loop_end = samples.size()
	return w


func _tone(freq: float, dur: float, vol: float, slide: float = 0.0, harm: float = 0.0) -> AudioStreamWAV:
	var n: int = int(SR * dur)
	var s := PackedFloat32Array()
	s.resize(n)
	var ph := 0.0
	for i in n:
		var t: float = float(i) / float(SR)
		var f: float = freq * (1.0 + slide * t / dur)
		ph += TAU * f / float(SR)
		var env: float = minf(1.0, float(i) / (SR * 0.004)) * (1.0 - float(i) / float(n))
		s[i] = (sin(ph) + harm * sin(ph * 2.0)) * vol * env
	return _wav_from(s)


func _noise(dur: float, vol: float, rising: bool) -> AudioStreamWAV:
	var n: int = int(SR * dur)
	var s := PackedFloat32Array()
	s.resize(n)
	var rng := RandomNumberGenerator.new()
	rng.seed = 4242
	var lp := 0.0
	for i in n:
		var t: float = float(i) / float(n)
		var cutoff: float = (0.06 + 0.34 * t) if rising else (0.40 - 0.32 * t)
		lp = lerpf(lp, rng.randf_range(-1.0, 1.0), cutoff)
		var env: float = minf(1.0, float(i) / (SR * 0.008)) * (1.0 - t * t)
		s[i] = lp * vol * env * 2.2
	return _wav_from(s)


func _notes(notes: Array) -> AudioStreamWAV:
	var total := 0
	for nn in notes:
		total += int(SR * float(nn[1]))
	var s := PackedFloat32Array()
	s.resize(total)
	var off := 0
	for nn in notes:
		var freq: float = float(nn[0])
		var dur: float = float(nn[1])
		var vol: float = float(nn[2])
		var n: int = int(SR * dur)
		var ph := 0.0
		for i in n:
			ph += TAU * freq / float(SR)
			var env: float = minf(1.0, float(i) / (SR * 0.005)) * (1.0 - float(i) / float(n) * 0.75)
			s[off + i] = (sin(ph) + 0.2 * sin(ph * 2.0)) * vol * env
		off += n
	return _wav_from(s)


func _build() -> void:
	_streams["click"] = _tone(720.0, 0.05, 0.3, 0.25)
	_streams["select"] = _notes([[659.0, 0.045, 0.24], [880.0, 0.06, 0.22]])
	_streams["rotate"] = _tone(420.0, 0.06, 0.26, 0.45, 0.2)
	_streams["snap"] = _notes([[988.0, 0.045, 0.28], [1319.0, 0.06, 0.26]])
	_streams["place_exact"] = _notes([[523.0, 0.07, 0.3], [659.0, 0.07, 0.3], [784.0, 0.07, 0.3], [1047.0, 0.18, 0.32]])
	_streams["place_free"] = _notes([[440.0, 0.07, 0.26], [494.0, 0.12, 0.24]])
	_streams["invalid"] = _tone(190.0, 0.16, 0.32, -0.28, 0.35)
	_streams["undo"] = _tone(520.0, 0.09, 0.26, -0.4)
	_streams["reset"] = _noise(0.2, 0.2, false)
	_streams["start"] = _notes([[523.0, 0.08, 0.3], [659.0, 0.08, 0.3], [784.0, 0.14, 0.32]])
	_streams["complete"] = _notes([[523.0, 0.1, 0.32], [659.0, 0.1, 0.32], [784.0, 0.1, 0.32], [1047.0, 0.13, 0.34], [1319.0, 0.34, 0.34]])
	_streams["next"] = _notes([[784.0, 0.07, 0.28], [988.0, 0.07, 0.28], [1175.0, 0.16, 0.3]])
	_streams["pop"] = _tone(1040.0, 0.07, 0.24, 0.35, 0.2)


func play(name: String, pitch: float = 1.0, vol_db: float = -7.0) -> void:
	if muted or not _streams.has(name):
		return
	var p: AudioStreamPlayer = _players[_idx]
	_idx = (_idx + 1) % _players.size()
	p.stream = _streams[name]
	p.pitch_scale = pitch
	p.volume_db = vol_db
	p.play()
