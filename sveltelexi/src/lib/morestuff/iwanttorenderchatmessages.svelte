<script lang="ts">
	import { pullinfo } from '$lib/remote/data.remote';
	import { onMount } from 'svelte';
	import { team2, team3, defaultmatch, archorhidden } from './const.svelte';
	import type { chatmessage, matchdata } from './types';
	// import {defaultmatch} from "./const.svelte"
	import Vote from '$lib/morestuff/vote.svelte';

	import Hover from '$lib/morestuff/followingmouse.svelte';
	import { ChatMessage } from '$lib/morestuff/const.svelte';
	import { usewsstore } from '$lib/morestuff/websocketsearch';
	// import { untrack } from 'svelte';
	import type { HTMLButtonAttributes } from 'svelte/elements';
	import { goto } from '$app/navigation';
	import { message } from 'valibot';
	import { createSubscriber } from 'svelte/reactivity';
	import { match } from '$app/paths';
	import { json } from '@sveltejs/kit';

	let {
		match_id,
		account_id,
		matchthing = defaultmatch
	}: {
		match_id: number;
		account_id: number;
		matchthing: matchdata;
	} = $props();
	// let match = $state<matchdata | null>(defaultmatch);
	// const request = $derived.by(() => {
	// 	return pullinfo({
	// 		queryparam: match_id,
	// 		querycolumn: 'match_id',
	// 		querytable: 'chatmessages'
	// 	});
	// });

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
		// console.log('yipeeee');
		getchatmessagesforaccount(match_id, true);
	});
	const trackStore = createSubscriber((update) => usewsstore.subscribe(update));
	let isdone = $derived.by(() => {
		trackStore();

		return usewsstore.getState().isdone;
	});
	let chatmessages = $derived.by(() => {
		trackStore();
		return usewsstore
			.getState()
			.messages.filter((msg) => msg.match_id === match_id)
			.toSorted((a, b) => a.chat_number - b.chat_number);
	});
	const emptyMatchId = $derived(chatmessages.length === 0 ? match_id : null);
	// let showEmptyMessage = $state(false);
	// $effect(() => {
	// 	showEmptyMessage = false;
	// 	if (emptyMatchId === null) return;

	// 	const timer = setTimeout(() => {
	// 		showEmptyMessage = true;
	// 	}, 500);
	// 	return () => clearTimeout(timer);
	// });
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
	let leaveTimer: ReturnType<typeof setTimeout> | undefined;
	let renderhover = $state<number | null>(null);
	const smallest = $derived(
		chatmessages?.length
			? Math.min(
					0,
					chatmessages.reduce((min, message) => Math.min(min, message.game_time), Infinity)
				)
			: 0
	);
	function numberWithCommas(x: number) {
		return x.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ',');
	}
	const colours = ['rgb(230, 84, 84)', 'gray', 'rgb(180,180,0)'];
	// $effect(() => {console.log(chatmessages[0])})
</script>

<div class="scrollthingy">
	<!-- YIPPEEE -->
	{#if renderhover}
		<Hover>{@render stats(chatmessages[renderhover])}</Hover>
	{/if}

	{#if chatmessages.length}
		<div class="fucking_css_fucking_grids">
			{#each chatmessages as message, i}
				<!-- <div class="displayamessage" > -->
				{@render bigmessage(message,i)}
				<!-- </div> -->
			{/each}
		</div>
	{:else if isdone}
		no chat messages found
	{:else}
		loading
	{/if}
	<!-- <div class = "dqwdwqdwq"> </div> -->
</div>

{#snippet bigmessage(message: chatmessage,index:number)}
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
	<div
		style="position:relative;width:fit-content"
		role="presentation"
		onmouseenter={() => {
			if (leaveTimer) clearTimeout(leaveTimer);
			renderhover = index;
		}}
		onmouseleave={() => {
			leaveTimer = setTimeout(() => {
				renderhover = null;
			}, 100);
		}}
	>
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
		{#if renderhover === index}
			<Vote ishovered={true} {message} style="padding:0px; max-height:10px; transform: translate(-10px,0px);background-color:rgba(255,255,255,0.3);box-shadow: 0px 0px 1px 3px rgba(255,255,255,0.3); top: 0px" />
		<!-- {JSON.stringify(renderhover)}
		{JSON.stringify(message)} -->
			{/if}
	</div>
{/snippet}
{#snippet stats(message: chatmessage)}
	<div>
		<div class="chatstatholder match-stats match-stat">
			<dl-hero-minimap-icon
				hero-id={matchthing.players[message.account_id].class_id ?? 2}
				no-hover-scale={true}
			>
			</dl-hero-minimap-icon>
			<span class="match-stat-value" style={`color: ${colours[0]}`}>{message.kills}</span>
			<span class="match-stat-value" style={`color: ${colours[1]}`}>{message.deaths}</span>
			<span class="match-stat-value" style={`color: ${colours[2]}`}>{message.assists}</span>
			<span class="match-stat-value" style={'color: rgb(153, 255, 214)'}
				>{message.souls.toLocaleString()}</span
			>
		</div>
		<div class="chatstatholder match-stats match-stat">
			<Vote ishovered={false} {message} style="" />
		</div>
	</div>
{/snippet}
