<script lang="ts">
	import { pullinfo } from '$lib/remote/data.remote';
	import { onMount } from 'svelte';
	import { team2, team3 } from './const.svelte';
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
	const teamBadge = $derived(player?.team === 2 ? team2 : player?.team === 3 ? team3 : undefined);
	const stats = [
		{ key: 'kills', label: 'Kills', bestLabel: 'Most kills' },
		{ key: 'deaths', label: 'Deaths', bestLabel: 'Fewest deaths' },
		{ key: 'assists', label: 'Assists', bestLabel: 'Most assists' }
	] as const;
	const beststats = $derived.by(() => {
		const players = Object.values(match?.players ?? {});
		if (players.length === 0) return null;

		return players.reduce<Record<'kills' | 'deaths' | 'assists', number | null>>(
			(best, { kills, deaths, assists }) => {
				if (kills != null && (best.kills == null || kills > best.kills)) best.kills = kills;
				if (deaths != null && (best.deaths == null || deaths < best.deaths)) best.deaths = deaths;
				if (assists != null && (best.assists == null || assists > best.assists)) best.assists = assists;
				return best;
			},
			{ kills: null, deaths: null, assists: null }
		);
	});
	const result = $derived(
		player?.team == null || player.team === 5
			? undefined
			: match?.winning_team == null
				? 'Draw'
				: player.team === match.winning_team
					? 'Win'
					: 'Loss'
	);
	const colours = ["rgb(200, 84, 84)","gray","rgb(180,180,0)"]
	const modes: Record<string, string> = { Normal: 'Standard', StreetBrawl: 'Street Brawl' };
	const mode = $derived(match?.match_mode === 'Ranked' ? 'Ranked' : modes[match?.game_mode ?? '']);
	const date = $derived(match?.unix ? new Date(match.unix * 1000) : undefined);
</script>

<button class="CitadelMatchHistoryBlockLarge" class:win={result === 'Win'} class:loss={result === 'Loss'}>
<div class="teamStripe"></div>
<div style="max-height: 100%; position: relative">

	<div class="shovestufftorightandleft">
		<div class="match-details">
			{#if match}
				<div class="match-status">
					{#if result}<span class="match-result" style={`color: ${result === 'Win' ? 'rgb(97, 231, 97)' : result === 'Loss' ? 'rgb(200, 84, 84)' : 'pink'}`}>{result}</span>{/if}
					{mode ?? 'Unknown mode'}
					<div class="match-stats">
						{#each stats as { key, label, bestLabel },index (key)}
							{@const value = player?.[key]}
							{@const isBest = value != null && value === beststats?.[key]}
							{#if value != null}
								<span class="match-stat" class:prettyanimation={isBest}>
									{#if isBest && teamBadge}
										<span class="match-stat-burst" aria-hidden="true">{@render teamBadge()}</span>
									{/if}
									<span class="match-stat-value" style={`color: ${colours[index]}`}>{value}</span>
								</span>
							{/if}
						{/each}
					</div>
						
				</div>
			
				{#if match.duration_s != null}
					{@const duration = Math.floor(match.duration_s)}
					<time class="match-time" datetime={`PT${duration}S`} title="Match duration">
						{Math.floor(duration / 60)}:{String(duration % 60).padStart(2, '0')}
					</time>
				{/if}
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
		<div>
			<dl-hero-card
				show-branding
				hero-id={player.class_id}
				pose={result === 'Win' ? 'gloat' : result === 'Loss' ? 'critical' : 'default'}
				border-none="true"
				rounded="true"
				background="transparent"
				class="herothing"
			></dl-hero-card>
			</div>
		{/if}
	</div>
</div>
</button>
