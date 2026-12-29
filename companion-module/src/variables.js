const MAX_ITEMS = 100

function fmtRec(s) {
	s = Math.max(0, Math.floor(Number(s) || 0))
	const h = Math.floor(s / 3600)
	const m = Math.floor((s % 3600) / 60)
	return `${h}:${String(m).padStart(2, '0')}:${String(s % 60).padStart(2, '0')}`
}

function defs(self) {
	const v = [
		{ variableId: 'connected', name: 'Connected to the player (yes / no)' },
		{ variableId: 'version', name: 'Player version' },
		{ variableId: 'item_count', name: 'Number of items in the playlist' },
		{ variableId: 'selected', name: 'Selected item number' },
		{ variableId: 'selected_name', name: 'Selected item name' },
		{ variableId: 'mute_all', name: 'General mute (on / off)' },
		{ variableId: 'blackout', name: 'Blackout (on / off)' },
		{ variableId: 'release', name: 'Player release (e.g. Beta V0.72)' },
		{ variableId: 'countdown', name: 'First countdown: time shown' },
		{ variableId: 'countdown_state', name: 'First countdown: Running / Paused / Done' },
	]
	for (const o of self.outputChoices()) {
		const n = o.id
		v.push(
			{ variableId: `out${n}_name`, name: `Output ${n}: name` },
			{ variableId: `out${n}_state`, name: `Output ${n}: Playing / Paused / Stopped` },
			{ variableId: `out${n}_item`, name: `Output ${n}: item playing` },
			{ variableId: `out${n}_item_index`, name: `Output ${n}: number of the item playing` },
			{ variableId: `out${n}_pos`, name: `Output ${n}: elapsed time` },
			{ variableId: `out${n}_rem`, name: `Output ${n}: remaining time` },
			{ variableId: `out${n}_dur`, name: `Output ${n}: duration` },
			{ variableId: `out${n}_volume`, name: `Output ${n}: volume` },
			{ variableId: `out${n}_mute`, name: `Output ${n}: mute (on / off)` },
			{ variableId: `out${n}_on`, name: `Output ${n}: window on (on / off)` },
			{ variableId: `out${n}_rec`, name: `Output ${n}: recording time (or empty)` },
			{ variableId: `out${n}_engine`, name: `Output ${n}: video engine (Qt / dual / classic)` },
			{ variableId: `out${n}_loop`, name: `Output ${n}: Loop of the item on air (on / off)` },
			{ variableId: `out${n}_vcam`, name: `Output ${n}: virtual camera (on / off)` },
			{ variableId: `out${n}_ndi`, name: `Output ${n}: NDI (on / off)` },
			{ variableId: `out${n}_pct`, name: `Output ${n}: progress (%)` },
			{ variableId: `out${n}_kind`, name: `Output ${n}: kind of item on air (file, youtube, countdown, composite_input …)` },
			{ variableId: `out${n}_split`, name: `Output ${n}: audio / video split (audio / video / empty)` },
			...[1, 2, 3, 4].map((k) => ({ variableId: `out${n}_pip${k}`, name: `Output ${n}: number of the item in PiP ${k} (or empty)` })),
		)
	}
	const n = Math.min(MAX_ITEMS, (self.state.items || []).length)
	for (let k = 1; k <= Math.max(n, 12); k++)
		v.push({ variableId: `item${k}_name`, name: `Item ${k}: name` }, { variableId: `item${k}_cd`, name: `Item ${k}: countdown time (if it is a countdown)` })
	return v
}

function values(self) {
	const st = self.state || {}
	const v = {
		connected: 'yes',
		version: st.version || '',
		item_count: (st.items || []).length,
		selected: st.selected || 0,
		selected_name: ((st.items || [])[(st.selected || 0) - 1] || {}).name || '',
		mute_all: st.mute_all ? 'on' : 'off',
		blackout: st.blackout ? 'on' : 'off',
		release: st.release || '',
	}
	const cd = (st.items || []).find((x) => x.cd)
	v.countdown = cd ? cd.cd.text : ''
	v.countdown_state = cd ? (cd.cd.done ? 'Done' : cd.cd.running ? 'Running' : 'Paused') : ''
	for (const o of st.outputs || []) {
		const n = o.num
		v[`out${n}_name`] = o.name
		v[`out${n}_state`] = o.playing ? 'Playing' : o.paused ? 'Paused' : 'Stopped'
		v[`out${n}_item`] = o.item
		v[`out${n}_item_index`] = o.item_index
		v[`out${n}_pos`] = o.live ? 'LIVE' : o.pos_txt
		v[`out${n}_rem`] = o.live ? 'LIVE' : o.rem_txt
		v[`out${n}_dur`] = o.live ? '' : o.dur_txt
		v[`out${n}_volume`] = o.volume
		v[`out${n}_mute`] = o.mute ? 'on' : 'off'
		v[`out${n}_on`] = o.on ? 'on' : 'off'
		v[`out${n}_rec`] = o.rec ? fmtRec(o.rec_time) : ''
		v[`out${n}_engine`] = o.engine || ''
		v[`out${n}_loop`] = o.repeat ? 'on' : 'off'
		v[`out${n}_vcam`] = o.vcam ? 'on' : 'off'
		v[`out${n}_ndi`] = o.ndi ? 'on' : 'off'
		v[`out${n}_pct`] = Math.round(Number(o.pct) || 0)
		v[`out${n}_kind`] = o.kind || ''
		v[`out${n}_split`] = o.av || ''
		for (let k = 1; k <= 4; k++) v[`out${n}_pip${k}`] = (o.pips && o.pips[k]) || ''
	}
	const items = st.items || []
	for (let k = 1; k <= Math.max(Math.min(MAX_ITEMS, items.length), 12); k++) {
		v[`item${k}_name`] = (items[k - 1] || {}).name || ''
		v[`item${k}_cd`] = ((items[k - 1] || {}).cd || {}).text || ''
	}
	self.setVariableValues(v)
}

module.exports = function (self) {
	self.setVariableDefinitions(defs(self))
}
module.exports.values = values
