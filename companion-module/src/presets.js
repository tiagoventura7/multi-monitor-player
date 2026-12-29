const { combineRgb } = require('@companion-module/base')

const WHITE = combineRgb(255, 255, 255)
const BLACK = combineRgb(0, 0, 0)
const GREY = combineRgb(40, 40, 40)
const RED = combineRgb(200, 0, 0)
const GREEN = combineRgb(0, 150, 60)

function btn(category, name, text, actionId, options, feedbacks = [], size = '14') {
	return {
		type: 'button',
		category,
		name,
		style: { text, size, color: WHITE, bgcolor: GREY },
		steps: [{ down: [{ actionId, options }], up: [] }],
		feedbacks,
	}
}

module.exports = function (self) {
	const L = self.label
	const p = {}
	for (const o of self.outputChoices()) {
		const n = o.id
		const cat = `Output ${n}`
		p[`out${n}_play`] = btn(cat, 'Play / Pause', `⏯\\n$(${L}:out${n}_rem)`, 'pause', { output: n, state: 'toggle' }, [
			{ feedbackId: 'output_playing', options: { output: n }, style: { bgcolor: GREEN, color: WHITE } },
			{ feedbackId: 'output_paused', options: { output: n }, style: { bgcolor: combineRgb(230, 160, 0), color: BLACK } },
		])
		p[`out${n}_stop`] = btn(cat, 'Stop', '⏹\\nSTOP', 'stop', { output: n })
		p[`out${n}_prev`] = btn(cat, 'Play previous item', '⏮\\nPREV', 'prev', { output: n })
		p[`out${n}_next`] = btn(cat, 'Play next item', '⏭\\nNEXT', 'next', { output: n })
		for (let k = 1; k <= 4; k++) {
			p[`out${n}_pip${k}`] = btn(cat, `PiP ${k} (selected item / stop)`, `PiP ${k}\\n$(${L}:out${n}_pip${k})`, 'pip', { output: n, pip: k, item: 0, state: 'toggle' }, [
				{ feedbackId: 'output_pip', options: { output: n, pip: k }, style: { bgcolor: GREEN, color: WHITE } },
			])
		}
		p[`out${n}_orig_audio`] = btn(cat, 'Return to original audio', 'ORIG\\nAUDIO', 'orig_audio', { output: n }, [
			{ feedbackId: 'output_split', options: { output: n }, style: { bgcolor: combineRgb(230, 160, 0), color: BLACK } },
		])
		p[`out${n}_orig_video`] = btn(cat, 'Return to original video', 'ORIG\\nVIDEO', 'orig_video', { output: n }, [
			{ feedbackId: 'output_split', options: { output: n }, style: { bgcolor: combineRgb(230, 160, 0), color: BLACK } },
		])
		p[`out${n}_onoff`] = btn(cat, 'Turn On / Off', `$(${L}:out${n}_name)\\nON/OFF`, 'output', { output: n, state: 'toggle' }, [
			{ feedbackId: 'output_on', options: { output: n }, style: { bgcolor: RED, color: WHITE } },
		])
		p[`out${n}_mute`] = btn(cat, 'Mute', `MUTE\\n$(${L}:out${n}_name)`, 'mute', { output: n, state: 'toggle' }, [
			{ feedbackId: 'output_mute', options: { output: n }, style: { bgcolor: RED, color: WHITE } },
		])
		p[`out${n}_volup`] = btn(cat, 'Volume +5', `VOL +\\n$(${L}:out${n}_volume)`, 'volume_adjust', { output: n, delta: 5 })
		p[`out${n}_voldown`] = btn(cat, 'Volume -5', `VOL -\\n$(${L}:out${n}_volume)`, 'volume_adjust', { output: n, delta: -5 })
		p[`out${n}_rec`] = btn(cat, 'Record', `⏺ REC\\n$(${L}:out${n}_rec)`, 'rec', { output: n, state: 'toggle' }, [
			{ feedbackId: 'output_rec', options: { output: n }, style: { bgcolor: RED, color: WHITE } },
		])
		p[`out${n}_ndi`] = btn(cat, 'NDI Output', 'NDI\\nOUT', 'ndi', { output: n, state: 'toggle' }, [
			{ feedbackId: 'output_ndi', options: { output: n }, style: { bgcolor: GREEN, color: WHITE } },
		])
		p[`out${n}_time`] = {
			type: 'button',
			category: cat,
			name: 'Remaining time (turns red in the last 10 s)',
			style: { text: `$(${L}:out${n}_item)\\n$(${L}:out${n}_rem)`, size: 'auto', color: WHITE, bgcolor: BLACK },
			steps: [{ down: [], up: [] }],
			feedbacks: [{ feedbackId: 'output_ending', options: { output: n, secs: 10 }, style: { bgcolor: RED, color: WHITE } }],
		}
	}
	for (const o of self.outputChoices()) {
		const n = o.id
		const cat = `Output ${n}`
		p[`out${n}_playonly`] = btn(cat, 'Play (resume / next item)', '▶\\nPLAY', 'play_output', { output: n }, [
			{ feedbackId: 'output_playing', options: { output: n }, style: { bgcolor: GREEN, color: WHITE } },
		])
		p[`out${n}_loop`] = btn(cat, 'Loop the item on air', '🔁\\nLOOP', 'loop', { output: n, item: 0, state: 'toggle' }, [
			{ feedbackId: 'output_loop', options: { output: n }, style: { bgcolor: GREEN, color: WHITE } },
		])
		p[`out${n}_vcam`] = btn(cat, 'Virtual camera', 'CAM\\nVIRTUAL', 'vcam', { output: n, state: 'toggle' }, [
			{ feedbackId: 'output_vcam', options: { output: n }, style: { bgcolor: GREEN, color: WHITE } },
		])
		p[`out${n}_back10`] = btn(cat, 'Jump back 10 s', '⏪\\n-10 s', 'seek', { output: n, mode: 'delta', amount: -10 })
		p[`out${n}_fwd10`] = btn(cat, 'Jump forward 10 s', '⏩\\n+10 s', 'seek', { output: n, mode: 'delta', amount: 10 })
		p[`out${n}_name`] = {
			type: 'button',
			category: cat,
			name: "Output name in its colour",
			style: { text: `$(${L}:out${n}_name)`, size: 'auto', color: WHITE, bgcolor: BLACK },
			steps: [{ down: [], up: [] }],
			feedbacks: [{ feedbackId: 'output_color', options: { output: n } }],
		}
	}
	p.play_all = btn('General', 'Play all', '▶\\nALL', 'play_all', {}, [], '14')
	p.stop_all = btn('General', 'Stop all', '■\\nSTOP ALL', 'stop_all', {}, [], '14')
	p.cd_toggle = btn('Countdown', 'Countdown: start / pause', `⏯\\n$(${L}:countdown)`, 'countdown', { item: 0, do: 'toggle', value: 60 }, [
		{ feedbackId: 'countdown_done', options: { item: 0 }, style: { bgcolor: RED, color: WHITE } },
		{ feedbackId: 'countdown_running', options: { item: 0 }, style: { bgcolor: GREEN, color: WHITE } },
	], 'auto')
	p.cd_reset = btn('Countdown', 'Countdown: back to the start', '⟲\\nRESET', 'countdown', { item: 0, do: 'reset', value: 60 })
	p.cd_plus = btn('Countdown', 'Countdown: +1 min', '+1\\nMIN', 'countdown', { item: 0, do: 'add', value: 60 })
	p.cd_minus = btn('Countdown', 'Countdown: -1 min', '-1\\nMIN', 'countdown', { item: 0, do: 'add', value: -60 })
	const items = Math.max(12, Math.min(48, (self.state.items || []).length))
	for (let k = 1; k <= items; k++) {
		p[`item${k}`] = btn('Items', `Play item ${k}`, `${k}\\n$(${L}:item${k}_name)`, 'play_item', { item: k }, [
			{ feedbackId: 'item_on_air', options: { item: k }, style: { bgcolor: RED, color: WHITE } },
			{ feedbackId: 'item_selected', options: { item: k }, style: { bgcolor: combineRgb(0, 90, 200), color: WHITE } },
		], 'auto')
	}
	p.sel_next = btn('General', 'Select next item', 'SEL\\n▼', 'select_next', {})
	p.sel_prev = btn('General', 'Select previous item', 'SEL\\n▲', 'select_prev', {})
	p.go = btn('General', 'GO (selected item)', 'GO\\n$(' + L + ':selected_name)', 'go', {}, [], 'auto')
	p.blackout = btn('General', 'Blackout', 'BLACK\\nOUT', 'blackout', { state: 'toggle' }, [
		{ feedbackId: 'blackout', options: {}, style: { bgcolor: RED, color: WHITE } },
	])
	p.mute_all = btn('General', 'Mute all', 'MUTE\\nALL', 'mute', { output: 0, state: 'toggle' }, [
		{ feedbackId: 'mute_all', options: {}, style: { bgcolor: RED, color: WHITE } },
	])
	self.setPresetDefinitions(p)
}
