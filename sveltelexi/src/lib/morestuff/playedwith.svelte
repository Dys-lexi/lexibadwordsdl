<script lang="ts">
	import { getprofile, playedwithdetails } from '$lib/remote/data.remote';
	import Profile from '$lib/morestuff/profile.svelte';
	import type {
		BadWordsResponse,
		Userdetails,
		Badmessage,
		mutualmatches
	} from '$lib/morestuff/types';
	

	import { browser } from '$app/environment';
	import Miniprofile from './miniprofile.svelte';
	import type { PlayedWithResponse } from './types';
	import { playedwithResponse } from './config';
	let showmore = $state(false)
	let { account_id }: { account_id: number } = $props();
	const getmutuals = async (account_id: number) => {
		const data = await Promise.all([
			fetch(
				`https://api.deadlock-api.com/v1/players/${account_id}/mate-stats?same_party=false&min_matches_played=5`
			).then((response) => response.json()),
			fetch(
				`https://api.deadlock-api.com/v1/players/${account_id}/mate-stats?same_party=true&min_matches_played=5`
			).then((response) => response.json())
		]);
		const oants = data.flat();
		let seenalready: Array<number> = [];
		let returnable: Array<mutualmatches> = [];
		oants.forEach((thing) => {
			if (!seenalready.includes(thing.mate_id)) {
				returnable.push(thing);
			}
			seenalready.push(thing.mate_id);
		});
		returnable.toSorted((a, b) => a.matches_played -b.matches_played)
		return returnable
	};
	let mutuals = $derived(
		browser
			? await getmutuals(account_id)
			: Array<mutualmatches>(20).fill({
					mate_id: 0,
					wins: 0,
					matches_played: 0,
					matches: []
				})
	);
</script>
{#if mutuals.length}
<div class = "playedwithholderholder">
<div class= "bitsandbobs">People played with <button class="externalwebsite" onclick={() => {showmore = !showmore}}>Show {showmore && "less" || "more"}</button></div>
	<div class="playedwithholderw" class:skellyTheskeleton={!browser} style={`max-height:${showmore && "auto" || "60px"}`}	 >
	<!-- {mutuals.length} -->
	{#each mutuals.slice(0,showmore && Infinity || 20) as mutualdata, i}
		<Miniprofile
			account_id={mutualdata.mate_id}
			moredata={[
				`${mutualdata.matches_played} mutual game${(mutualdata.matches_played == 1 && '') || 's'}`
			]}
			winrate = {mutualdata.wins/mutualdata.matches_played}
		/>
	{/each}
	(All common people played with shown)
</div>
</div>
{/if}