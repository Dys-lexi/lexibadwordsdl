<script lang="ts">
	import { pullinfo } from '$lib/remote/data.remote';
	import { onMount } from 'svelte';
	import type { matchdata } from './types';
	// import {defaultmatch} from "./const.svelte"
	// import { untrack } from 'svelte';
	let { match_id, account_id }: { match_id: number; account_id: number } = $props();
	let match = $state<matchdata | null>();
	const data = $derived(
		pullinfo({ queryparam: match_id, querycolumn: 'account_id', querytable: 'matchinfo' })
	);
		// const wqdwqdwq = untrack(() => account_id);
	
		
	onMount(() => {
		Promise.resolve(data)
			.then(({ data, status }) => {
				match = status === 200 ? (data as matchdata) : null;
			})
			.catch(() => (match = null));
	});

	const player = $derived(match?.players?.[account_id]);
	const result = $derived(
		player?.team == null || player.team === 5
			? undefined
			: match?.winning_team == null
				? 'Draw'
				: player.team === match.winning_team
					? 'Win'
					: 'Loss'
	);
	const modes: Record<string, string> = { Normal: 'Standard', StreetBrawl: 'Street Brawl' };
	const mode = $derived(match?.match_mode === 'Ranked' ? 'Ranked' : modes[match?.game_mode ?? '']);
	const date = $derived(match?.unix ? new Date(match.unix * 1000) : undefined);
</script>

<button class="CitadelMatchHistoryBlockLarge" class:win={result === 'Win'} class:loss={result === 'Loss'}>
<div style="max-height: 100%">
<div class="teamStripe"></div>
	<div class="shovestufftorightandleft">
		<div class="match-details">
			{#if match}
				<div class="match-status">
					{#if result}<span class="match-result" style={`color: ${result === 'Win' ? 'rgb(97, 231, 97)' : result === 'Loss' ? 'rgb(200, 84, 84)' : 'pink'}`}>{result}</span>{/if}
					{mode ?? 'Unknown mode'}
					<!-- <div>{skel}</div> -->
				</div>
				{#if date}
					<time class="match-time" datetime={date.toISOString()}>
						{date.toLocaleString(undefined, { dateStyle: 'short', timeStyle: 'short' })}
					</time>
				{/if}
			{:else}
				<span class="match-status">{match === null ? 'Match unavailable' : 'Loading match…'}</span>
			{/if}
		</div>
		{#if player?.class_id != null}
			<dl-hero-card
				show-branding
				hero-id={player.class_id}
				pose={result === 'Win' ? 'gloat' : result === 'Loss' ? 'critical' : 'default'}
				border-none="true"
				rounded="true"
				background="transparent"
			></dl-hero-card>
		{/if}
	</div>
</div>
</button>
