const { combineRgb } = require('@companion-module/base')

module.exports = function (self) {
	const outOpt = {
		type: 'dropdown',
		id: 'output',
		label: 'Output',
		default: self.outputChoices()[0].id,
		choices: self.outputChoices(),
	}
	const red = { bgcolor: combineRgb(200, 0, 0), color: combineRgb(255, 255, 255) }
	const green = { bgcolor: combineRgb(0, 150, 60), color: combineRgb(255, 255, 255) }
	const amber = { bgcolor: combineRgb(230, 160, 0), color: combineRgb(0, 0, 0) }
	const o = (fb) => self.output(fb.options.output) || {}

	self.setFeedbackDefinitions({
		output_playing: {
			name: 'Output is playing',
			type: 'boolean',
			defaultStyle: green,
			options: [outOpt],
			callback: (fb) => !!o(fb).playing,
		},
		output_paused: {
			name: 'Output is paused',
			type: 'boolean',
			defaultStyle: amber,
			options: [outOpt],
			callback: (fb) => !!o(fb).paused,
		},
		output_on: {
			name: 'Output window is on',
			type: 'boolean',
			defaultStyle: red,
			options: [outOpt],
			callback: (fb) => !!o(fb).on,
		},
		output_mute: {
			name: 'Output is muted',
			type: 'boolean',
			defaultStyle: red,
			options: [outOpt],
			callback: (fb) => !!o(fb).mute,
		},
		output_rec: {
			name: 'Output is recording',
			type: 'boolean',
			defaultStyle: red,
			options: [outOpt],
			callback: (fb) => !!o(fb).rec,
		},
		output_ndi: {
			name: 'NDI Output is on',
			type: 'boolean',
			defaultStyle: green,
			options: [outOpt],
			callback: (fb) => !!o(fb).ndi,
		},
		output_ending: {
			name: 'Output: item ending (remaining time below)',
			type: 'boolean',
			defaultStyle: red,
			options: [outOpt, { type: 'number', id: 'secs', label: 'Seconds', default: 10, min: 1, max: 600 }],
			callback: (fb) => {
				const x = o(fb)
				return !!x.playing && !x.live && x.dur > 0 && x.rem <= Number(fb.options.secs)
			},
		},
		output_pip: {
			name: 'PiP is on (an item plays in it)',
			type: 'boolean',
			defaultStyle: green,
			options: [outOpt, { type: 'dropdown', id: 'pip', label: 'PiP', default: 1, choices: [1, 2, 3, 4].map((n) => ({ id: n, label: `PiP ${n}` })) }],
			callback: (fb) => !!(o(fb).pips && o(fb).pips[fb.options.pip]),
		},
		output_split: {
			name: 'Output: audio / video split (audio only, video only or Composite input)',
			type: 'boolean',
			defaultStyle: amber,
			options: [outOpt],
			callback: (fb) => !!o(fb).av,
		},
		output_pip_hidden: {
			name: 'PiP is hidden (PiP: off - it keeps playing)',
			type: 'boolean',
			defaultStyle: amber,
			options: [outOpt, { type: 'dropdown', id: 'pip', label: 'PiP', default: 1, choices: [1, 2, 3, 4].map((n) => ({ id: n, label: `PiP ${n}` })) }],
			callback: (fb) => (o(fb).pip_hidden || []).includes(Number(fb.options.pip)),
		},
		output_loop: {
			name: 'Output: the item on air is on Loop',
			type: 'boolean',
			defaultStyle: green,
			options: [outOpt],
			callback: (fb) => !!o(fb).repeat,
		},
		output_vcam: {
			name: 'Output: virtual camera on',
			type: 'boolean',
			defaultStyle: green,
			options: [outOpt],
			callback: (fb) => !!o(fb).vcam,
		},
		output_color: {
			name: "Output's colour (the colour it has in the player)",
			type: 'advanced',
			options: [outOpt],
			callback: (fb) => {
				const c = String(o(fb).color || '')
				const m = /^#([0-9a-f]{6})$/i.exec(c)
				return m ? { bgcolor: parseInt(m[1], 16), color: combineRgb(255, 255, 255) } : {}
			},
		},
		item_loop: {
			name: 'Item is on Loop',
			type: 'boolean',
			defaultStyle: green,
			options: [{ type: 'number', id: 'item', label: 'Item number', default: 1, min: 1, max: 9999 }],
			callback: (fb) => !!((self.state.items || [])[Number(fb.options.item) - 1] || {}).repeat,
		},
		countdown_running: {
			name: 'Countdown is running',
			type: 'boolean',
			defaultStyle: green,
			options: [{ type: 'number', id: 'item', label: 'Item number (0 = the first countdown)', default: 0, min: 0, max: 9999 }],
			callback: (fb) => {
				const c = self.countdown(fb.options.item)
				return !!(c && c.running)
			},
		},
		countdown_done: {
			name: 'Countdown reached zero',
			type: 'boolean',
			defaultStyle: red,
			options: [{ type: 'number', id: 'item', label: 'Item number (0 = the first countdown)', default: 0, min: 0, max: 9999 }],
			callback: (fb) => {
				const c = self.countdown(fb.options.item)
				return !!(c && c.done)
			},
		},
		item_on_air: {
			name: 'Item is on air (playing on any output)',
			type: 'boolean',
			defaultStyle: red,
			options: [{ type: 'number', id: 'item', label: 'Item number', default: 1, min: 1, max: 9999 }],
			callback: (fb) =>
				(self.state.outputs || []).some((x) => x.item_index === Number(fb.options.item) && (x.playing || x.paused)),
		},
		item_selected: {
			name: 'Item is selected',
			type: 'boolean',
			defaultStyle: amber,
			options: [{ type: 'number', id: 'item', label: 'Item number', default: 1, min: 1, max: 9999 }],
			callback: (fb) => self.state.selected === Number(fb.options.item),
		},
		blackout: {
			name: 'Blackout is on',
			type: 'boolean',
			defaultStyle: red,
			options: [],
			callback: () => !!self.state.blackout,
		},
		mute_all: {
			name: 'General mute is on',
			type: 'boolean',
			defaultStyle: red,
			options: [],
			callback: () => !!self.state.mute_all,
		},
	})
}
