<script lang="ts">
	import './profile.css';
	import type { playedwithitem } from '$lib/morestuff/types';
	// export { Profile , };
	import { pullinfo } from '$lib/remote/data.remote';
	import * as v from 'valibot';
	import Hover from '$lib/morestuff/followingmouse.svelte';

	import { Playerdeadlock } from '$lib/morestuff/types';

	import { page } from '$app/state';
	// import Hoverprofile from '$lib/morestuff/hoverprofile.svelte';
	import Profile from '$lib/morestuff/profile.svelte';
	import { getsteamurl } from '$lib/morestuff/getstemurl';

	// let {steam64:string,profiledefault = {} as Userdetails} = $props();
	// import { mousePosition } from './store.js';
	async function copylink(steam64: string) {
		await navigator.clipboard.writeText(`${page.url.origin}/${steam64}`);
	}
	let {
		account_id,
		moredata = [],
		winrate = null
	}: {
		account_id: number;
		winrate?: number | null;
		moredata?: string[];
	} = $props();
	let profilestuff = $derived(
		pullinfo({ queryparam: account_id, querycolumn: 'account_id', querytable: 'playerdetails' })
	);
	//   let {steam64, profiledefault = {} as Userdetails, recall = 3600 as number} = $derived(things)

	// let profilestuff: Userdetails}
	// const coords =  mousePosition()
	let renderhover = $state(false);
	let leaveTimer: ReturnType<typeof setTimeout> | undefined;
</script>

<a
	href={`/user/${account_id}`}
	class="playedwithstatsandwhatnot"
	onmouseenter={() => {
		if (leaveTimer) clearTimeout(leaveTimer);
		renderhover = true;
		// console.log('yipeee');
	}}
	onmouseleave={() => {
		leaveTimer = setTimeout(() => {
			renderhover = false;
		}, 20);
	}}
>
	{#await profilestuff}
		<img
			style="filter:blur(5px) brightness(20%) saturate(200%);"
			src={`https://avatars.fastly.steamstatic.com/fef49e7fa7e1997310d705b2a6158ff8dc1cdfeb.jpg`}
			class="bigblur hidme"
			alt=""
		/>
	{:then { data, status }}
		<img
			style="filter:blur(5px) brightness(20%) saturate(200%);"
			src={`https://avatars.fastly.steamstatic.com/${data[0].avatar}.jpg`}
			class="bigblur hidme"
			alt=""
		/>
	{/await}
	<div class="playedwithperson">
		{#if renderhover}
			<Hover>
				<Profile
					{account_id}
					moredata={winrate &&[
						...moredata,
						`${winrate.toLocaleString(undefined, {
							style: 'percent',
							maximumFractionDigits: 1
						})} mutual winrate`
					] || moredata}
				/></Hover
			>
		{/if}
		{#if winrate}
		<div class="playedwithpercent playedwithbad"></div>
		
		<div class="playedwithpercent" style={`height: ${winrate * 100}%`}></div>
	{/if}
		{#await profilestuff}
			<img
				src={`https://avatars.fastly.steamstatic.com/fef49e7fa7e1997310d705b2a6158ff8dc1cdfeb.jpg`}
				class="playedwithphoto"
				alt=""
			/>
		{:then { data, status }}
			{#if Array.isArray(data) && v.is(Playerdeadlock, data[0])}
				<!-- {#if personresults.frame}
						<img src={personresults.frame} class="avatarholder" alt="" />
					{/if} -->
				<img
					src={`https://avatars.fastly.steamstatic.com/${data[0].avatar}.jpg`}
					class="playedwithphoto"
					alt=""
				/>
			{:else}
				player not found :(
			{/if}
		{:catch error}
			could not load profile for {account_id} {error.message}
		{/await}
		{#await profilestuff}
			<!-- <div class="goawayoverflow playedwithname">Loading</div> -->
		{:then { data, status }}
			<div class="goawayoverflow playedwithname">{data[0].personaname}</div>
		{:catch error}
			could not load profile for {account_id} {error.message}
		{/await}
	</div>
	<div class="playedwithstats">
		<div class="badwordcounterw">{moredata[0]}</div>
	</div>
</a>
