<script lang="ts">
	import '../../user/[userid=userid]/Page.css';
	import { page } from '$app/state';
	import { metadata, pullinfo } from '$lib/remote/data.remote';
	import { usewsstore } from '$lib/morestuff/websocketsearch';
	import type { chatmessage, matchdata } from '$lib/morestuff/types';
	import Miniprofile from '$lib/morestuff/miniprofile.svelte';
	// import {teamcomp} from '$lib/morestuff/matchbanner.svelte';
	import Profile from '$lib/morestuff/profile.svelte';
	import { createSubscriber } from 'svelte/reactivity';
	import { render } from 'svelte/server';
	let leaveTimer: ReturnType<typeof setTimeout> | undefined;
	let renderhover = $state<number | null>(null);

	let match_id = $derived(parseInt((page.params.userid ??= '')));
	const account_id = $derived(parseInt(page.url.searchParams.get('account_id') ?? '0'));
	const matchinfo = $derived(await metadata(match_id));
	const chatmessages = $derived(
		await pullinfo({
			queryparam: match_id,
			querycolumn: 'match_id',
			querytable: 'chatmessages'
		})
	);
	const matchinfodb: matchdata = $derived(
		(
			await pullinfo({
				queryparam: match_id,
				querycolumn: 'account_id',
				querytable: 'matchinfo'
			})
		).data
	);
	// console.log(chatmessages)
</script>

<div class="playedwithholderw" style={`max-height:${(true && 'auto') || '60px'}`}>
	<!-- {mutuals.length} -->
	<!-- {#each mutuals as mutualdata, i}
		<Miniprofile
			account_id={mutualdata.mate_id}
			moredata={[
				`${mutualdata.matches_played} mutual game${(mutualdata.matches_played == 1 && '') || 's'}`
			]}
			winrate = {mutualdata.wins/mutualdata.matches_played}
		/>
	{/each} -->

	(All common people played with shown)
</div>
<!-- <div style="width: fit-content;"> -->
	{@render teamcomp(
		matchinfodb,
		matchinfodb.players[account_id || parseInt(Object.keys(matchinfodb.players)[0])]?.team ?? 2,
		account_id || parseInt(Object.keys(matchinfodb.players)[0])
	)}
<!-- </div> -->
<!-- eee -->
<!-- {JSON.stringify(chatmessages)}
{JSON.stringify(matchinfo)} -->

{#snippet teamcomp(match: matchdata, team: number, account_id: number)}
	{@const teams = [...new Set(Object.values(match.players).map((p) => p.team))]}
	<div class="teampcompmatchview">
		{#each teams.toSorted((a, b) => (a === team ? -1 : 1)) as i, x}
		<div class = "flexstuffforteams">
			{#each Object.entries(match.players).toSorted( (a, b) => (parseInt(a[0]) === account_id ? -1 : 1) ) as dqdq, j}
				{#if dqdq[1].team === i}
					<!-- <div class = "matchholder" style={`grid-row:${x+1} / span 1`}> -->
					<!-- <Miniprofile account_id={dqdq[1].account_id}/> -->
				<!-- eeee -->
				 <div class="teamcomphoverandwhatnot"	role="presentation"
		// onmouseenter={() => {
		// 	if (leaveTimer) clearTimeout(leaveTimer);
		// 	renderhover = dqdq[1].account_id;
		// }}
		// onmouseleave={() => {
		// 	leaveTimer = setTimeout(() => {
		// 		renderhover = null;
		// 	}, 100);
		// }}
		>
				<dl-hero-card
						hero-id={dqdq[1].class_id ?? 2}
						no-hover-scale={true}
						style={`grid-row:${x + 1} / span 1`}
						class={dqdq[1].team == 2 ? 'prettydropshadowblue' : 'prettydropshadowarch'}
					>
					</dl-hero-card>
					{#if renderhover === dqdq[1].account_id}
					<div class="Igetbigger" style = {`display:${renderhover === dqdq[1].account_id && "visible" || ""}`}>
						<Profile account_id={dqdq[1].account_id}/>
						</div>
					{/if}
					</div>
				{/if}
			{/each}
			</div>
		{/each}
	</div>
{/snippet}
