<script lang="ts">
	import './profile.css';
	import { Playerdeadlock } from '$lib/morestuff/types';
	// export { Profile , };
	import { copy } from './const.svelte';
	import { page } from '$app/state';
	import { pullinfo } from '$lib/remote/data.remote';
	import { getsteamurl } from '$lib/morestuff/getstemurl';
	import { is, number, object } from 'valibot';
	import * as v from 'valibot';

	const datedMatch = object({ match_id: number(), unix: number() });
	const matchIds = v.array(v.number());
	// let {steam64:string,profiledefault = {} as Userdetails} = $props();
	// import { mousePosition } from './store.js';
	async function copylink(steam64: string) {
		await navigator.clipboard.writeText(`${page.url.origin}/${steam64}`);
	}

let {
    account_id,
    moredata = []
}: {
    account_id: number;
    moredata?: string[];
} = $props();	// console.log("e,",account_id)
	let profilestuff = $derived(
		pullinfo({ queryparam: account_id, querycolumn: 'account_id', querytable: 'playerdetails' })
	);
	let mostrecentmatch = $derived(
		pullinfo({ queryparam: account_id, querycolumn: 'account_id', querytable: 'recentmatch' })
	);
	// let matchcount = $derived(
	// 	pullinfo({ queryparam: account_id, querycolumn: 'account_id', querytable: 'match_ids' })
	// );
	//   let {steam64, profiledefault = {} as Userdetails, recall = 3600 as number} = $derived(things)

	// let profilestuff: Userdetails}
	// const coords =  mousePosition()
</script>

<div class="woag">
	<div class="nameholderbad">
		<div class="nonowordavatarholder">
			{#await profilestuff}
				<img
					src={`https://avatars.fastly.steamstatic.com/fef49e7fa7e1997310d705b2a6158ff8dc1cdfeb_full.jpg`}
					class="nonowordavatar"
					alt=""
				/>
			{:then { data, status }}
				{#if Array.isArray(data) && v.is(Playerdeadlock, data[0])}
					<!-- {#if personresults.frame}
						<img src={personresults.frame} class="avatarholder" alt="" />
					{/if} -->
					<img
						src={`https://avatars.fastly.steamstatic.com/${data[0].avatar}_full.jpg`}
						class="nonowordavatar"
						alt=""
					/>
		{:else}
		player not found :(
				{/if}
			{:catch error}
				could not load profile for {account_id} {error.message}
			{/await}
		</div>

		{#await profilestuff then { data, status }}
			{#if Array.isArray(data) && v.is(Playerdeadlock, data[0])}
				<img
					src={`https://avatars.fastly.steamstatic.com/${data[0].avatar}_full.jpg`}
					class="bigblur"
					alt=""
				/>
			{/if}
		{:catch error}
			<!-- could not load profile for {steam64} {error.message} -->
		{/await}

		{' '}
		<div class="profileitems">
			<!-- {#if showcopy}
				<button onclick={() => copylink(steam64)} class="copyimage"> {@render copy()} </button>
			{/if} -->
			{#await profilestuff}
				<span class="nonowordcurrentusername">Loading Profile</span>
			{:then { data }}
				{#if Array.isArray(data) && v.is(Playerdeadlock, data[0])}
					{@const player = data[0]}
					{#if player.profileurl}
						<a class="nonowordcurrentusername underlineme" href={`/user/${account_id}`}
						// target="_blank"
							>{player.personaname}</a
						>
					{:else}
						<span class="nonowordcurrentusername">{player.personaname}</span>
					{/if}
				{/if}
			{:catch}
				<!-- Could not load name -->
			{/await}

			<!-- {#await profilestuff}
					<div class="badwordcounterw">Loading stats</div>
				{:then { data, status}}
	
					{#each Object.values(personresults.stats) as data, index (index)}
						{#if data && index == 0}
							<a class="badwordcounterw underlineme" href={`/${steam64}/aliases`}>{data}</a>
						{:else if data && index == 1}
							<a class="badwordcounterw underlineme" href={getsteamurl(steam64)}>{data}</a>
						{:else}
							<div class="badwordcounterw">{data}</div>
						{/if}
					{/each}
				{:catch error}
	
				{/await} -->
			<!-- {#await matchcount then { data }}
				{#if v.is(matchIds, data)}
					<div class="badwordcounterw">
						{data.length}
						{data.length === 1 ? 'match' : 'matches'}
					</div>
				{/if}
			{:catch error}
			 could not load profile for {steam64} {error.message} 
			{/await} -->

			{#await mostrecentmatch then { data }}
				{#if is(datedMatch, data)}
					<div class="badwordcounterw">
						Last seen
						{new Date(data.unix * 1000).toLocaleDateString( undefined,{
  weekday: undefined,
  year: "2-digit",
  month: "numeric",
  day: "numeric",
})}
					</div>
				{/if}
			{:catch error}
				<!-- could not load profile for {steam64} {error.message} -->
			{/await}
			{#each moredata as stuff}
			<div class="badwordcounterw">
						{stuff}
					</div>
			{/each}
		</div>
	</div>
</div>
