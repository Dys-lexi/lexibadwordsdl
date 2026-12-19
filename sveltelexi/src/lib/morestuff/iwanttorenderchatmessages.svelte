<script lang="ts">
	import { pullinfo } from '$lib/remote/data.remote';
	import { onMount } from 'svelte';
	import { team2, team3, defaultmatch, archorhidden } from './const.svelte';
	import type { chatmessage, matchdata } from './types';
	// import {defaultmatch} from "./const.svelte"
	import { ChatMessage } from '$lib/morestuff/const.svelte';
	import { usewsstore } from '$lib/morestuff/websocketsearch';
	// import { untrack } from 'svelte';
	import type { HTMLButtonAttributes } from 'svelte/elements';
	import { goto } from '$app/navigation';
	import { message } from 'valibot';
	import { createSubscriber } from 'svelte/reactivity';
	import { match } from '$app/paths';

	let {
		match_id,
		account_id,
		matchthing
	}: {
		match_id: number;
		account_id: number;
		matchthing: matchdata;
	} = $props();
	// let match = $state<matchdata | null>(defaultmatch);
	const request = $derived.by(() => {
		return pullinfo({
			queryparam: match_id,
			querycolumn: 'match_id',
			querytable: 'chatmessages'
		});
	});

	// console.log(matchthing)
	// const match = $derived.by(() => {
	// 	return pullinfo({
	// 		queryparam: match_id,
	// 		querycolumn: 'match_id',
	// 		querytable: 'matchinfo'
	// 	});
	const { connect, disconnect, getchatmessagesforaccount } = usewsstore.getState();
	$effect(() => {
		connect();
		console.log('yipeeee');
		getchatmessagesforaccount(match_id, true);
	});
	const trackStore = createSubscriber((update) => usewsstore.subscribe(update));

	let chatmessages = $derived.by(() => {
		trackStore();
		return usewsstore
			.getState()
			.messages.filter((msg) => msg.match_id === match_id)
			.toSorted((a, b) => a.chat_number - b.chat_number);
	});
	let anychatmessagesatall = $derived.by(() => {
		trackStore();
		// console.log("ee",usewsstore.getState().messages.length)
		return usewsstore.getState().messages.length > 0 || usewsstore.getState().messages.length != usewsstore.getState().messages.filter((msg) => msg.match_id === match_id).length
	});
	// console.log("I eat socks")
	// const chatmessages = $derived.by((): Array<chatmessage> | null => {
	// 	// console.log('yippee', match_id);
	// 	if (match_id) {
	// 		//
	// 		const response = request.current;

	// 		if (response === undefined) return null;
	// 		// console.log(response.data);
	// 		if (response.status !== 200) return null;
	// 		return response.data as Array<chatmessage>;
	// 	} else {
	// 		// return {...defaultmatch,players:{...defaultmatch.players,account_id:defaultmatch.players["0"]}};
	// 		return null;
	// 	}
	// });

	const smallest = $derived(
		chatmessages?.length
			? Math.min(
					0,
					chatmessages.reduce((min, message) => Math.min(min, message.game_time), Infinity)
				)
			: 0
	);
	// $effect(() => {console.log(chatmessages[0])})
</script>

<div class="scrollthingy">
	<!-- YIPPEEE -->
	{#if anychatmessagesatall}
		<div class="fucking_css_fucking_grids">
			{#each chatmessages as message, i}
				<!-- <div class="displayamessage" > -->
				<button
					onclick={async () => {
						await goto(`/user/${message.account_id}`);
					}}
					class="name"
					style={message.account_id == account_id ? `color:#99FFD6;` : 'color:#FFEFD7;'}
				>
					{matchthing?.players?.[message.account_id]?.personaname ?? 'IDK'}
				</button>
				{@render archorhidden((matchthing.players[message.account_id].team ?? 1) - 1)}
				<div style="position:relative">
					<div class="timer">
						{Math.floor((message.game_time - smallest) / 60)}:{String(
							(message.game_time - smallest) % 60
						).padStart(2, '0')}
					</div>

					{@render ChatMessage(
						message.text,
						message.all_chat,
						matchthing.players[message.account_id].class_id ?? 2
					)}
				</div>
				<!-- </div> -->
			{/each}
		</div>
	{:else}
		loading!
	<!-- {:else}
		loading! -->
	{/if}
	<!-- <div class = "dqwdwqdwq"> </div> -->
</div>
