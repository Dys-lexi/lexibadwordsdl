<script lang="ts">
	import { pullinfo } from '$lib/remote/data.remote';
	import { onMount } from 'svelte';
	import { team2, team3, defaultmatch, archorhidden } from './const.svelte';
	import type { matchdata } from './types';
	// import {defaultmatch} from "./const.svelte"
	// import { untrack } from 'svelte';
	import Hover from '$lib/morestuff/followingmouse.svelte';
	let {
		match_id,
		account_id,
		onclick,
		selected
	}: {
		match_id: number;
		account_id: number;
		onclick?: (
			event: MouseEvent & { currentTarget: HTMLButtonElement },
			match: matchdata | null
		) => void;
		selected: boolean;
	} = $props();
	// let match = $state<matchdata | null>(defaultmatch);
	const request = $derived.by(() => {
		return pullinfo({
			queryparam: match_id,
			querycolumn: 'account_id',
			querytable: 'matchinfo'
		});
	});
	const match = $derived.by((): matchdata | null => {
		if (match_id) {
			// console.log("yippee")
			const response = request.current;
			// console.log()
			if (response === undefined) return defaultmatch;
			if (response.status !== 200) return null;
			return response.data as matchdata;
		} else {
			return {
				...defaultmatch,
				players: { ...defaultmatch.players, account_id: defaultmatch.players['0'] }
			};
		}
	});
	let renderhover = $state<boolean>(false);
	// const wqdwqdwq = untrack(() => account_id);

	// console.log("yipee")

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
				if (assists != null && (best.assists == null || assists > best.assists))
					best.assists = assists;
				return best;
			},
			{ kills: null, deaths: null, assists: null }
		);
	});
	let leaveTimer: ReturnType<typeof setTimeout> | undefined;

	const result = $derived(
		player?.team == null || player.team === 5
			? undefined
			: match?.winning_team == null
				? 'Draw'
				: player.team === match.winning_team
					? 'Win'
					: 'Loss'
	);
	const colours = ['rgb(230, 84, 84)', 'gray', 'rgb(180,180,0)'];
	const modes: Record<string, string> = { Normal: 'Standard', StreetBrawl: 'Street Brawl' };
	const mode = $derived(match?.match_mode === 'Ranked' ? 'Ranked' : modes[match?.game_mode ?? '']);
	const date = $derived(match?.unix ? new Date(match.unix * 1000) : undefined);
</script>

<script module lang="ts">
    export { teamcomp };
</script>

{#if renderhover}
	<Hover>{@render teamcomp(match ?? defaultmatch, player?.team ?? 2 ,account_id)}</Hover>
{/if}

<button
	// role="presentation"
	onmouseenter={() => {
		if (leaveTimer) clearTimeout(leaveTimer);
		renderhover = true;
		// console.log('yipeee');
	}}
	onmouseleave={() => {
		leaveTimer = setTimeout(() => {
			renderhover = false;
		}, 100);
	}}
	onclick={(event) => onclick?.(event, match)}
	class={`CitadelMatchHistoryBlockLarge ${match_id && match && match.unix ? '' : 'skellyTheskeleton'}`}
	class:win={result === 'Win'}
	class:loss={result === 'Loss'}
>
	<!-- {index} -->
	<!-- {match_id} -->
	<!-- {selected} -->
	<div class="teamStripe" style={selected ? 'background-color:rgb(200,120,80)' : ''}></div>
	<div style="max-height: 100%; position: relative">
		<div class="shovestufftorightandleft">
			<div class="match-details">
				{#if match}
					<div class="match-status">
						{#if result}<span
								class="match-result"
								style={`color: ${result === 'Win' ? 'rgb(97, 231, 97)' : result === 'Loss' ? 'rgb(200, 84, 84)' : 'pink'}`}
								>{@render archorhidden((player?.team ?? 2) - 1)}{result}
							</span>{/if}
						{mode ?? 'Unknown mode'}
						<div class="match-stats">
							{#each stats as { key, label, bestLabel }, index (key)}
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
					<span class="match-status"
						>{match_id === null ? 'Match unavailable' : 'Loading match…'}</span
					>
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
{#snippet teamcomp(match: matchdata,team:number,account_id:number)}
{@const teams = [...new Set(Object.values(match.players).map(p => p.team))]}
<div class="teamcomp">

	{#each teams.toSorted((a, b) => a  === team ? -1 : 1) as i,x}
		
			{#each Object.entries(match.players).toSorted((a, b) => parseInt(a[0])  === account_id ? -1 : 1) as dqdq, j}
				{#if dqdq[1].team === i}
					 <dl-hero-minimap-icon hero-id={dqdq[1].class_id ?? 2} no-hover-scale={true} class={dqdq[1].team == 2 ?"prettydropshadowblue" : "prettydropshadowarch"} style={`grid-row:${x+1} / span 1`}> </dl-hero-minimap-icon>

				{/if}
			{/each}
		
	{/each}
	</div>
{/snippet}
