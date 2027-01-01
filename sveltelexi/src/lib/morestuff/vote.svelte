<script lang="ts">
	import { vote } from '$lib/remote/data.remote';
	// import type { message } from 'valibot';
	import type { chatmessage, matchdata, Votestats } from '$lib/morestuff/types';

	import { VoteIcon } from './const.svelte';
	import { object } from 'valibot';

	let pendingLikes = $state<Partial<Record<'up' | 'down' | 'happy', boolean>>>({});
	let {
		ishovered,
		message,
		style = ""
	}: {
		ishovered: boolean;
		message: chatmessage;
		style: string
	} = $props();
	const buttons: Array<{ direction: 'up' | 'down' | 'happy'; color: string }> = [
		{ direction: 'up', color: 'rgba(80, 220, 120, 1)' },
		{ direction: 'down', color: 'rgba(250, 50, 50, 1)' },
		{ direction: 'happy', color: 'rgba(255, 210, 80, 1)' }
	];
	// let leaveTimer: ReturnType<typeof setTimeout> | undefined;
	// let renderhover = $state(false);
</script>

<div class="votebox" style={style} role="presentation">
	{#if ishovered}
		{#each buttons as { direction, color } (direction)}
			<button
				class="voteiconw"
				disabled={pendingLikes[direction] !== undefined}
				onclick={async () => {
					const priorvoteheld = message.votestats[direction]?.liked ?? false;
					pendingLikes[direction] = !priorvoteheld;

					try {
						await vote({
							type: direction,
							chat_number: message.chat_number,
							match_id: message.match_id,
							priorvoteheld
						});
					} finally {
						delete pendingLikes[direction];
					}
				}}
			>
				{@render VoteIcon(
					direction,
					(pendingLikes[direction] ?? message.votestats[direction]?.liked) ? color : 'transparent'
				)}
			</button>
		{/each}
	{:else}
		{#each buttons as { direction, color } (direction)}
			{@const stats = message.votestats[direction]}
			{@const liked = stats?.liked ?? false}
			{@const predicted = pendingLikes[direction] ?? liked}
			{@const count = (stats?.count ?? 0) - Number(liked) + Number(predicted)}
			{#if count > 0}
				<div class="voteiconcounter" style:color>{count}</div>
			{/if}
		{/each}
	{/if}
</div>
