const { InstanceBase, Regex, runEntrypoint, InstanceStatus } = require('@companion-module/base')
const UpgradeScripts = require('./upgrades')
const UpdateActions = require('./actions')
const UpdateFeedbacks = require('./feedbacks')
const UpdateVariableDefinitions = require('./variables')
const UpdatePresets = require('./presets')

class MultiMonitorPlayerInstance extends InstanceBase {
	constructor(internal) {
		super(internal)
		this.state = { outputs: [], items: [] }
		this.pollTimer = null
		this.shape = ''
		this.failures = 0
	}

	async init(config) {
		this.config = config
		this.updateStatus(InstanceStatus.Connecting)
		this.rebuild()
		this.startPolling()
	}

	async destroy() {
		this.stopPolling()
	}

	async configUpdated(config) {
		this.config = config
		this.stopPolling()
		this.updateStatus(InstanceStatus.Connecting)
		this.startPolling()
	}

	getConfigFields() {
		return [
			{
				type: 'static-text',
				id: 'info',
				width: 12,
				label: 'Information',
				value:
					'Controls the Multi-Monitor Player through its HTTP control API (port 47810 by default). ' +
					'The player must be running; use 127.0.0.1 when Companion runs on the same computer.',
			},
			{ type: 'textinput', id: 'host', label: 'Player IP', width: 8, default: '127.0.0.1', regex: Regex.IP },
			{ type: 'textinput', id: 'port', label: 'Port', width: 4, default: '47810', regex: Regex.PORT },
			{ type: 'textinput', id: 'key', label: 'Advanced Settings Password (required: the same as in the player)', width: 6, default: '' },
			{ type: 'number', id: 'poll', label: 'Refresh (ms)', width: 4, default: 250, min: 100, max: 5000 },
		]
	}

	baseUrl() {
		const host = (this.config && this.config.host) || '127.0.0.1'
		const port = (this.config && this.config.port) || '47810'
		return `http://${host}:${port}/api`
	}

	async request(cmd, params = {}) {
		const q = new URLSearchParams()
		for (const [k, v] of Object.entries(params)) {
			if (v !== undefined && v !== null && v !== '') q.set(k, String(v))
		}
		if (this.config && this.config.key) q.set('key', this.config.key)
		const url = `${this.baseUrl()}/${cmd}${q.toString() ? '?' + q.toString() : ''}`
		const res = await fetch(url, { signal: AbortSignal.timeout(4000), headers: { 'X-Client': 'Companion' } })
		const body = await res.json().catch(() => ({}))
		if (!res.ok) throw new Error(body.error || `HTTP ${res.status}`)
		return body
	}

	// any action of the player's Triggers window (Composite input, audio / video only, LEDWALL, PiP show / hide …)
	async trigger(action, params = {}) {
		return this.send('trigger', { action, ...params })
	}

	async send(cmd, params) {
		try {
			await this.request(cmd, params)
			setTimeout(() => this.poll(), 60)
		} catch (e) {
			// the player answers why a command did nothing (e.g. «record» with Resolution / FPS on «Original»)
			this.log('warn', `${cmd}: ${e.message}`)
		}
	}

	startPolling() {
		this.stopPolling()
		const every = Math.max(100, Number(this.config && this.config.poll) || 250)
		this.pollTimer = setInterval(() => this.poll(), every)
		this.poll()
	}

	stopPolling() {
		if (this.pollTimer) clearInterval(this.pollTimer)
		this.pollTimer = null
	}

	async poll() {
		if (this.polling) return
		this.polling = true
		try {
			const st = await this.request('state')
			this.failures = 0
			this.state = st
			this.updateStatus(InstanceStatus.Ok)
			const shape = JSON.stringify([
				(st.outputs || []).map((o) => [o.num, o.name, o.color]),
				(st.items || []).map((i) => i.name),
			])
			if (shape !== this.shape) {
				this.shape = shape
				this.rebuild()
			}
			this.updateVariables()
			this.checkFeedbacks()
		} catch (e) {
			this.failures++
			if (this.failures === 3) {
				this.updateStatus(InstanceStatus.ConnectionFailure, e.message)
				this.log('error', `No answer from the player at ${this.baseUrl()}: ${e.message}`)
			}
		} finally {
			this.polling = false
		}
	}

	outputChoices(withAll = false) {
		const list = (this.state.outputs || []).map((o) => ({ id: o.num, label: `${o.num}: ${o.name}` }))
		if (!list.length) for (let n = 1; n <= 4; n++) list.push({ id: n, label: `Output ${n}` })
		return withAll ? [{ id: 0, label: 'All (general)' }, ...list] : list
	}

	countdown(item) {
		const items = this.state.items || []
		const k = Number(item) || 0
		if (k > 0) return (items[k - 1] || {}).cd || null
		const it = items.find((x) => x.cd)
		return it ? it.cd : null
	}

	output(num) {
		return (this.state.outputs || []).find((o) => o.num === Number(num))
	}

	rebuild() {
		this.updateActions()
		this.updateFeedbacks()
		this.updateVariableDefinitions()
		this.updatePresets()
	}

	updateActions() {
		UpdateActions(this)
	}

	updateFeedbacks() {
		UpdateFeedbacks(this)
	}

	updateVariableDefinitions() {
		UpdateVariableDefinitions(this)
	}

	updatePresets() {
		UpdatePresets(this)
	}

	updateVariables() {
		UpdateVariableDefinitions.values(this)
	}
}

runEntrypoint(MultiMonitorPlayerInstance, UpgradeScripts)
