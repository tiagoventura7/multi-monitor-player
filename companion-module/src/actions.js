const STATE = [
	{ id: 'toggle', label: 'Toggle' },
	{ id: '1', label: 'On' },
	{ id: '0', label: 'Off' },
]

const PIPS = [1, 2, 3, 4].map((n) => ({ id: n, label: `PiP ${n}` }))
const TRIGGER_ACTIONS = require('./trigger_actions')

// every action of the player's Shortcuts window (name used by /api/action)
const SHORTCUTS = [
	['play_selected', 'Play selected item'],
	['pause_all', 'Play / Pause (all outputs)'],
	['stop_all', 'Stop all'],
	['play_all', 'Play all'],
	['next', 'Play next item'],
	['prev', 'Play previous item'],
	['sel_down', 'Next item (selection)'],
	['sel_up', 'Previous item (selection)'],
	['seek_back5', 'Seek -5 s'],
	['seek_fwd5', 'Seek +5 s'],
	['seek_back30', 'Seek -30 s'],
	['seek_fwd30', 'Seek +30 s'],
	['frame_back', 'Frame back'],
	['frame_fwd', 'Frame forward'],
	['mark_in', 'Mark In'],
	['mark_out', 'Mark Out'],
	['marks_clear', 'Clear marks'],
	['fullscreen', 'Output window / fullscreen'],
	['mute', 'Mute (general)'],
	['blackout', 'Blackout'],
	['sel_ext_up', 'Extend selection up'],
	['sel_ext_down', 'Extend selection down'],
	['move_up', 'Move item up'],
	['move_down', 'Move item down'],
	['select_all', 'Select all'],
	['duplicate', 'Duplicate item'],
	['remove', 'Remove item'],
	['save', 'Save show'],
	['open', 'Open show'],
	['lock_kb', 'Lock keyboard'],
].map(([id, label]) => ({ id, label }))

module.exports = function (self) {
	const outOpt = {
		type: 'dropdown',
		id: 'output',
		label: 'Output',
		default: self.outputChoices()[0].id,
		choices: self.outputChoices(),
	}
	const stateOpt = { type: 'dropdown', id: 'state', label: 'State', default: 'toggle', choices: STATE }

	self.setActionDefinitions({
		play_item: {
			name: 'Play item (playlist number)',
			options: [{ type: 'number', id: 'item', label: 'Item number', default: 1, min: 1, max: 9999 }],
			callback: async (ev) => self.send('play', { item: ev.options.item }),
		},
		select_item: {
			name: 'Select item (playlist number)',
			options: [{ type: 'number', id: 'item', label: 'Item number', default: 1, min: 1, max: 9999 }],
			callback: async (ev) => self.send('select', { item: ev.options.item }),
		},
		go: {
			name: 'GO (play the selected item)',
			options: [],
			callback: async () => self.send('go'),
		},
		pause: {
			name: 'Play / Pause',
			options: [outOpt, { ...stateOpt, label: 'Paused' }],
			callback: async (ev) => self.send('pause', { output: ev.options.output, state: ev.options.state }),
		},
		stop: {
			name: 'Stop',
			options: [outOpt],
			callback: async (ev) => self.send('stop', { output: ev.options.output }),
		},
		next: {
			name: 'Play next item (on the output)',
			options: [outOpt],
			callback: async (ev) => self.send('next', { output: ev.options.output }),
		},
		prev: {
			name: 'Play previous item (on the output)',
			options: [outOpt],
			callback: async (ev) => self.send('prev', { output: ev.options.output }),
		},
		select_next: {
			name: 'Select next item (moves the selection, does not play)',
			options: [],
			callback: async () => self.send('select_next'),
		},
		select_prev: {
			name: 'Select previous item (moves the selection, does not play)',
			options: [],
			callback: async () => self.send('select_prev'),
		},
		pip: {
			name: 'PiP: play an item in a PiP / stop it',
			options: [
				outOpt,
				{ type: 'dropdown', id: 'pip', label: 'PiP', default: 1, choices: PIPS },
				{ type: 'number', id: 'item', label: 'Item number (0 = the selected item)', default: 0, min: 0, max: 9999 },
				{ ...stateOpt, label: 'State (On = play, Off = stop)' },
			],
			callback: async (ev) => {
				const p = { output: ev.options.output, pip: ev.options.pip, state: ev.options.state }
				if (Number(ev.options.item) > 0) p.item = ev.options.item
				return self.send('pip', p)
			},
		},
		shortcut: {
			name: 'Run an action of the Shortcuts window',
			options: [{ type: 'dropdown', id: 'name', label: 'Action', default: 'play_selected', choices: SHORTCUTS }],
			callback: async (ev) => self.send('action', { name: ev.options.name }),
		},
		play_output: {
			name: 'Play (an output: resumes it when paused, plays its next item when stopped)',
			options: [outOpt],
			callback: async (ev) => self.send('play', { output: ev.options.output }),
		},
		play_all: {
			name: 'Play all outputs',
			options: [],
			callback: async () => self.send('action', { name: 'play_all' }),
		},
		stop_all: {
			name: 'Stop all outputs',
			options: [],
			callback: async () => self.send('action', { name: 'stop_all' }),
		},
		seek: {
			name: 'Seek (go to a time / jump / go to a %)',
			options: [
				outOpt,
				{
					type: 'dropdown',
					id: 'mode',
					label: 'How',
					default: 'value',
					choices: [
						{ id: 'value', label: 'Go to (seconds)' },
						{ id: 'delta', label: 'Jump +/- (seconds)' },
						{ id: 'pct', label: 'Go to (% of the item)' },
					],
				},
				{ type: 'number', id: 'amount', label: 'Amount', default: 0, min: -36000, max: 36000, step: 0.1 },
			],
			callback: async (ev) => self.send('seek', { output: ev.options.output, [ev.options.mode]: ev.options.amount }),
		},
		loop: {
			name: 'Loop (repeat) an item',
			options: [
				outOpt,
				{ type: 'number', id: 'item', label: 'Item number (0 = the item on air on the output)', default: 0, min: 0, max: 9999 },
				stateOpt,
			],
			callback: async (ev) => {
				const p = { state: ev.options.state }
				if (Number(ev.options.item) > 0) p.item = ev.options.item
				else p.output = ev.options.output
				return self.send('loop', p)
			},
		},
		countdown: {
			name: 'Countdown: start / pause / reset / set …',
			options: [
				{ type: 'number', id: 'item', label: 'Item number (0 = the first countdown)', default: 0, min: 0, max: 9999 },
				{
					type: 'dropdown',
					id: 'do',
					label: 'Do',
					default: 'toggle',
					choices: [
						{ id: 'toggle', label: 'Start / pause' },
						{ id: 'start', label: 'Start' },
						{ id: 'pause', label: 'Pause' },
						{ id: 'reset', label: 'Back to the start' },
						{ id: 'restart', label: 'Restart (from the start, running)' },
						{ id: 'stop', label: 'Stop (paused at the start)' },
						{ id: 'set', label: 'Set the time (seconds)' },
						{ id: 'add', label: 'Add / take time (+/- seconds)' },
						{ id: 'mode_toggle', label: 'Count down / up (switch)' },
						{ id: 'negative_toggle', label: 'Negative counting (on / off)' },
					],
				},
				{ type: 'number', id: 'value', label: 'Seconds (for Set / Add)', default: 60, min: -86400, max: 86400 },
			],
			callback: async (ev) => {
				const p = { do: ev.options.do }
				if (Number(ev.options.item) > 0) p.item = ev.options.item
				if (ev.options.do === 'set' || ev.options.do === 'add') p.value = ev.options.value
				return self.send('countdown', p)
			},
		},
		vcam: {
			name: 'Virtual camera of an output',
			options: [outOpt, stateOpt],
			callback: async (ev) => self.send('vcam', { output: ev.options.output, state: ev.options.state }),
		},
		output_onoff: {
			name: 'Output window: Turn On / Off',
			options: [outOpt, stateOpt],
			callback: async (ev) => self.send('output', { output: ev.options.output, state: ev.options.state }),
		},
		volume_set: {
			name: 'Volume: set',
			options: [outOpt, { type: 'number', id: 'value', label: 'Volume (0-100)', default: 100, min: 0, max: 100, range: true }],
			callback: async (ev) => self.send('volume', { output: ev.options.output, value: ev.options.value }),
		},
		volume_adjust: {
			name: 'Volume: up / down',
			options: [outOpt, { type: 'number', id: 'delta', label: 'Change (+/-)', default: 5, min: -100, max: 100 }],
			callback: async (ev) => self.send('volume', { output: ev.options.output, delta: ev.options.delta }),
		},
		mute: {
			name: 'Mute (an output or all)',
			options: [{ ...outOpt, choices: self.outputChoices(true), default: 0 }, stateOpt],
			callback: async (ev) => self.send('mute', { output: ev.options.output, state: ev.options.state }),
		},
		blackout: {
			name: 'Blackout (all outputs)',
			options: [stateOpt],
			callback: async (ev) => self.send('blackout', { state: ev.options.state }),
		},
		rec: {
			name: 'Record (with the last settings used in the player)',
			options: [outOpt, stateOpt],
			callback: async (ev) => self.send('rec', { output: ev.options.output, state: ev.options.state }),
		},
		audio_only: {
			name: 'Play the audio only of an item (the video on air goes on)',
			options: [{ type: 'number', id: 'item', label: 'Item number', default: 1, min: 1, max: 9999 }],
			callback: async (ev) => self.trigger('av_audio_only', { target: ev.options.item }),
		},
		video_only: {
			name: 'Play the video only of an item (the audio on air goes on)',
			options: [{ type: 'number', id: 'item', label: 'Item number', default: 1, min: 1, max: 9999 }],
			callback: async (ev) => self.trigger('av_video_only', { target: ev.options.item }),
		},
		orig_audio: {
			name: 'Output: return to original audio',
			options: [outOpt],
			callback: async (ev) => self.trigger('av_orig_audio', { output: ev.options.output }),
		},
		orig_video: {
			name: 'Output: return to original video',
			options: [outOpt],
			callback: async (ev) => self.trigger('av_orig_video', { output: ev.options.output }),
		},
		composite_input: {
			name: 'Composite input: change its video / audio source',
			options: [
				{ type: 'number', id: 'item', label: 'Composite input (item number)', default: 1, min: 1, max: 9999 },
				{
					type: 'dropdown',
					id: 'which',
					label: 'Source',
					default: 'audio',
					choices: [
						{ id: 'video', label: 'Video' },
						{ id: 'audio', label: 'Audio' },
					],
				},
				{
					type: 'textinput',
					id: 'source',
					label: 'Item number, file path or URL (empty = none)',
					default: '',
					useVariables: true,
				},
			],
			callback: async (ev, ctx) => {
				const src = ctx ? await ctx.parseVariablesInString(ev.options.source || '') : ev.options.source || ''
				return self.trigger(ev.options.which === 'video' ? 'ci_video' : 'ci_audio', { target: ev.options.item, value: src })
			},
		},
		pip_show: {
			name: 'PiP: show / hide (keeps playing, with its fades)',
			options: [outOpt, { type: 'dropdown', id: 'pip', label: 'PiP', default: 1, choices: PIPS }, { ...stateOpt, label: 'Shown' }],
			callback: async (ev) => {
				const o = self.output(ev.options.output) || {}
				const hidden = (o.pip_hidden || []).includes(Number(ev.options.pip))
				const st = ev.options.state
				const show = st === 'toggle' ? hidden : st === '1'
				return self.trigger(show ? 'pip_on' : 'pip_off', { output: ev.options.output, pip: ev.options.pip })
			},
		},
		pip_mode: {
			name: 'PiP: Fullscreen / Manual (its own size and place)',
			options: [
				outOpt,
				{ type: 'dropdown', id: 'pip', label: 'PiP', default: 1, choices: PIPS },
				{
					type: 'dropdown',
					id: 'mode',
					label: 'Mode',
					default: 'full',
					choices: [
						{ id: 'full', label: 'Fullscreen' },
						{ id: 'manual', label: 'Manual' },
					],
				},
			],
			callback: async (ev) => self.trigger('pip_state', { output: ev.options.output, pip: ev.options.pip, value: ev.options.mode }),
		},
		ledwall: {
			name: 'LEDWALL (NovaStar) of an output',
			options: [
				outOpt,
				{
					type: 'dropdown',
					id: 'do',
					label: 'Do',
					default: 'led_bright',
					choices: TRIGGER_ACTIONS.filter((a) => a[0].startsWith('led_')).map((a) => ({ id: a[0], label: a[1].replace(/^LEDWALL: /, '') })),
				},
				{ type: 'textinput', id: 'value', label: 'Value (brightness 0-100, mode, source, pattern, preset…)', default: '', useVariables: true },
			],
			callback: async (ev, ctx) => {
				const val = ctx ? await ctx.parseVariablesInString(ev.options.value || '') : ev.options.value || ''
				return self.trigger(ev.options.do, { output: ev.options.output, value: val })
			},
		},
		trigger_action: {
			name: 'Run any action of the Triggers window',
			options: [
				{
					type: 'dropdown',
					id: 'action',
					label: 'Action',
					default: 'play_item',
					choices: TRIGGER_ACTIONS.map((a) => ({ id: a[0], label: a[1] })),
				},
				{
					type: 'textinput',
					id: 'target',
					label: 'Target: item number / output number («1», PiP: «1:p2») / countdown number (empty = all) / trigger id',
					default: '',
					useVariables: true,
				},
				{ type: 'textinput', id: 'value', label: 'Value (as «Action value» in the Triggers window)', default: '', useVariables: true },
			],
			callback: async (ev, ctx) => {
				const parse = async (t) => (ctx ? ctx.parseVariablesInString(t || '') : t || '')
				return self.trigger(ev.options.action, { target: await parse(ev.options.target), value: await parse(ev.options.value) })
			},
		},
		ndi: {
			name: 'NDI Output',
			options: [outOpt, stateOpt],
			callback: async (ev) => self.send('ndi', { output: ev.options.output, state: ev.options.state }),
		},
	})
}
