<script lang="ts">
	import { vote } from '$lib/remote/data.remote';
	// import type { message } from 'valibot';
	import type { chatmessage, matchdata } from '$lib/morestuff/types';

	import { VoteIcon } from './const.svelte';
	let {
		ishovered,
		message
	}: {
		ishovered: boolean;
		message: chatmessage;
	} = $props();
	const buttons: Array<{ direction: 'up' | 'down' | 'happy'; color: string }> = [
		{ direction: 'up', color: 'rgba(80, 220, 120, 1)' },
		{ direction: 'down', color: 'rgba(240, 80, 80, 1)' },
		{ direction: 'happy', color: 'rgba(255, 210, 80, 1)' }
	];
	let leaveTimer: ReturnType<typeof setTimeout> | undefined;
	let renderhover = $state(false);
</script>

<div
	class="votebox"
	role="presentation"
	onmouseenter={() => {
		if (leaveTimer) clearTimeout(leaveTimer);
		renderhover = true;
	}}
	onmouseleave={() => {
		renderhover=false
	}}
>
	{#if ishovered || renderhover || true  }
		{#each buttons as { direction, color } (direction)}
			<button
				class="voteiconw"
				onclick={() => {
					vote({ type: direction, chat_number: message.chat_number, match_id: message.match_id });
				}}
			>
				{@render VoteIcon(direction, color)}
			</button>
			<div class="voteiconcounter" style:color>e</div>
		{/each}
	{/if}
</div>
