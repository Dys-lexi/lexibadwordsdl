<script lang="ts">
	import { pullinfo } from '$lib/remote/data.remote';
	import { onMount } from 'svelte';
	import { team2, team3, defaultmatch } from './const.svelte';
	import type { chatmessage, matchdata } from './types';
	// import {defaultmatch} from "./const.svelte"
	import { ChatMessage } from '$lib/morestuff/const.svelte';
	// import { untrack } from 'svelte';
	import type { HTMLButtonAttributes } from 'svelte/elements';
	let {
		match_id,
		account_id
	}: {
		match_id: number;
		account_id: number;
	} = $props();
	// let match = $state<matchdata | null>(defaultmatch);
	const request = $derived.by(() => {
		return pullinfo({
			queryparam: match_id,
			querycolumn: 'match_id',
			querytable: 'chatmessages'
		});
	});
	const match = $derived.by(() => {
		return pullinfo({
			queryparam: match_id,
			querycolumn: 'match_id',
			querytable: 'matchinfo'
		});
	});
	const matchinfo = $derived.by((): matchdata | null => {
		console.log('yippee', match_id);
		if (match_id) {
			//
			const response = match.current;

			if (response === undefined) return null;
			console.log(response.data);
			if (response.status !== 200) return null;
			return response.data as matchdata;
		} else {
			// return {...defaultmatch,players:{...defaultmatch.players,account_id:defaultmatch.players["0"]}};
			return null;
		}
	});
	// console.log("I eat socks")
	const chatmessages = $derived.by((): Array<chatmessage> => {
		console.log('yippee', match_id);
		if (match_id) {
			//
			const response = request.current;

			if (response === undefined) return [];
			console.log(response.data);
			if (response.status !== 200) return [];
			return response.data as Array<chatmessage>;
		} else {
			// return {...defaultmatch,players:{...defaultmatch.players,account_id:defaultmatch.players["0"]}};
			return [];
		}
	});
	// $effect(() => {console.log(chatmessages[0])})
</script>

<div>
	<!-- YIPPEEE -->
	 <div class="fucking_css_fucking_grids">
	{#each chatmessages as message, i}
		<!-- <div class="displayamessage" > -->
			<div class="name" style={message.account_id == account_id ? `color:#99FFD6;` : "color:#FFEFD7;"}>{matchinfo?.players?.[message.account_id]?.personaname ?? "IDK"}</div>
			{@render ChatMessage(
				message.text,
				message.all_chat,
				matchinfo?.players?.[message.account_id]?.class_id ?? 56
			)}
		<!-- </div> -->
	{/each}
	</div>
</div>
