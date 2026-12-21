# SPDX-License-Identifier: AGPL-3.0-or-later
# Placeholder sounds generated in code: short sine blips with a fast attack and decay.
# Used until real audio assets arrive (Phase 4); listed in assets.json as generated in code.
extends RefCounted

const RATE := 22050
# preset -> list of [frequency Hz, seconds]
const PRESETS := {
	"tap": [[1200.0, 0.035]],
	"pop": [[660.0, 0.05], [990.0, 0.05]],
	"success": [[523.25, 0.09], [659.25, 0.09], [783.99, 0.18]],
	"fail": [[392.0, 0.12], [311.13, 0.22]],
}


static func has(preset: String) -> bool:
	return PRESETS.has(preset)


static func make(preset: String, loop := false) -> AudioStreamWAV:
	var bytes := PackedByteArray()
	for note in PRESETS.get(preset, []):
		var count := int(note[1] * RATE)
		var start := bytes.size()
		bytes.resize(start + count * 2)
		for i in count:
			var t := float(i) / RATE
			var env := minf(1.0, t / 0.004) * exp(-t * 5.0 / note[1])
			var sample := sin(TAU * note[0] * t) * env * 0.6
			bytes.encode_s16(start + i * 2, int(sample * 32767.0))
	var wav := AudioStreamWAV.new()
	wav.format = AudioStreamWAV.FORMAT_16_BITS
	wav.mix_rate = RATE
	wav.stereo = false
	wav.data = bytes
	if loop:
		wav.loop_mode = AudioStreamWAV.LOOP_FORWARD
		wav.loop_end = bytes.size() / 2
	return wav
