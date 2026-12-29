<script lang="ts">
	import { pullinfo } from '$lib/remote/data.remote';
	import { onMount } from 'svelte';
	import { team2, team3, defaultmatch, archorhidden } from './const.svelte';
	import type { chatmessage, matchdata } from './types';
	// import {defaultmatch} from "./const.svelte"
	import Hover from '$lib/morestuff/followingmouse.svelte';
	import { ChatMessage } from '$lib/morestuff/const.svelte';
	import { usewsstore } from '$lib/morestuff/websocketsearch';
	// import { untrack } from 'svelte';
	import type { HTMLButtonAttributes } from 'svelte/elements';
	import { goto } from '$app/navigation';
	// import { message } from 'valibot';
	import { createSubscriber } from 'svelte/reactivity';
	import { match } from '$app/paths';

	let {
		message
	}: {
		message: chatmessage;
	} = $props();

	function getRandomInt(max: number) {
		return Math.floor(Math.random() * max);
	}
	// let box: HTMLDivElement;
	let rowheight = $state([1, 1]);
	let overflows = $state(true);
	onMount(() => {
		// const overflows = $derived(box == undefined ? true  : box.scrollHeight > box.clientHeight)
		//
		// while (overflows){
		//     rowheight[0]
		// }

		const observer = new ResizeObserver(fitRows);
		// observer.observe(box);
		return () => observer.disconnect();
		function fitRows() {
			if (!overflows) {
				observer.disconnect();
				return;
			}
			// overflows = box.scrollHeight > box.clientHeight;
			if (overflows) {
				rowheight[Math.min(getRandomInt(Math.max(2, rowheight[0] + 1)), 1)] += 1;
				// once it gets above 1 rows, it'll be more likely to choose column :)
			}
		}
	});

	let choseWidth = false;
</script>

{#if !overflows}
	<div
		class="deadlock-chat deadlockbigchat autohider"
		// bind:this={box}
		style={`  grid-column:span ${rowheight[1]};grid-row:span ${rowheight[0]}; transform: translate(${getRandomInt(2) * 0 + 1 - 1}px,${getRandomInt(2) * 0 + 1 - 1}px)`}
		class:allchat={message.all_chat}
	>
		{message.text}

		{#if message.isbad}
			<img
				class="corrupted"
				src="https://assets-bucket.deadlock-api.com/assets-api-res/images/shop/corrupted_items/item_frame_corrupted.png"
				alt=""
			/>
		{/if}
	</div>
{:else}
<div style="position:absolute" class="chatrenderer hideit">
	<div
		class="deadlock-chat deadlockbigchat"
		// bind:this={box}
		style={` grid-column:span ${rowheight[1]};grid-row:span ${rowheight[0]}; transform: translate(${getRandomInt(2) * 0 + 1 - 1}px,${getRandomInt(2) * 0 + 1 - 1}px)`}
		class:allchat={message.all_chat}
	>
		{message.text}

		{#if message.isbad}
			<img
				class="corrupted"
				src="https://assets-bucket.deadlock-api.com/assets-api-res/images/shop/corrupted_items/item_frame_corrupted.png"
				alt=""
			/>
		{/if}
	</div>
</div>
{/if}
