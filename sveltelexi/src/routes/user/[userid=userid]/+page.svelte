<script lang="ts">
	// let { data } = $props();
	// import {}
	import './Pageold.css';
	import './Page.css';
		import Playedwith from '$lib/morestuff/playedwith.svelte';
	import Profile from '$lib/morestuff/profile.svelte';
	import Matchbanner from '$lib/morestuff/matchbanner.svelte';
	import Iwanttorenderchatmessages from '$lib/morestuff/iwanttorenderchatmessages.svelte';
	import { getmatchids } from '$lib/remote/data.remote';
	import { page } from '$app/state';
	import type { matchdata, Playerdeadlock } from '$lib/morestuff/types';
	import InfiniteLoading, { type StateChanger } from 'svelte-infinite-loading';
	import { onMount, tick, untrack } from 'svelte';
	let rowoverride = $state(0);
	// import { search } from '$lib/remote/data.remote';
	// let person = await(search({name:page.params.userid??= "",querycount:10,strict:true}))
	import type { PageData } from './$types';
	let { data }: { data: PageData } = $props();
	// let output = $derived(data.match_ids);
	const fakematchcount = 80;
	const skellyresults = $state({
		match_ids: Array(fakematchcount).fill(0) as number[],
		actualmatches: [] as Record<number, number>,
		loading: true,
		status: 570,
		data: [] as Playerdeadlock[]
	});
	let matchthing = $state<matchdata>();
	let account_id = $derived(parseInt((page.params.userid ??= '')));
	let resetpls = $state(0);
	const initial = untrack(() => data);
	let selected = $state<number | null>(null);
	let matchGrid: HTMLDivElement;
	const getbuild = async(match_id:number) => {
		try {
		const metadata = await fetch (`https://api.deadlock-api.com/v1/matches/${match_id}/metadata`)
		return (await metadata.json()).hero_build_ids[account_id]
		}
		catch 
		{}
		return 0
		
	}
	if (!initial.promise) {
		// console.log("woa here")
		// console.log(initial)
		Object.assign(skellyresults, initial.match_ids, initial.profile, { loading: false });
		// console.log(skellyresults);
		// skellyresults = $derived({...skellyresults,loading:false})
		// console.log(skellyresults)
		// console.log(initial)
	} else {
		// console.log("sob here")
		onMount(() => {
			Promise.resolve(initial.profile)
				.then((result) => {
					skellyresults.data = result.data;
					// skellyresults.loading = false;
					// console.log('yipee');
				})
				.catch(() => {
					// Object.assign(skellyresults, { status: 500, loading: false });
				})
				.finally(() => {
					// resetpls++;
					// shouldshow = 0
					// 	Promise.resolve(getmatchids({ account_id:parseInt(page.params.userid??= ""),offset:80,limit:0 }))
					// 	.then((result) => {
					// 	skellyresults.match_ids = [...skellyresults.match_ids,...result.match_ids]
					// 	skellyresults.loading = false;					console.log('yipee');
					// 	})
					// 	.catch(() => {
					// 		Object.assign(skellyresults, { status: 500, loading: false });
					// })
					// .finally(() => {
					// 	resetpls++;
					// 	});
				});
			Promise.resolve(initial.match_ids)
				.then((result) => {
					skellyresults.match_ids = [
						...result.match_ids,
						...(skellyresults.loading ? [] : skellyresults.match_ids)
					];
					skellyresults.loading = false;
					// console.log('yipee');
				})
				.catch(() => {
					Object.assign(skellyresults, { status: 500, loading: false });
				})
				.finally(() => {
					resetpls++;
					// shouldshow = 0
					// 	Promise.resolve(getmatchids({ account_id:parseInt(page.params.userid??= ""),offset:80,limit:0 }))
					// 	.then((result) => {
					// 	skellyresults.match_ids = [...skellyresults.match_ids,...result.match_ids]
					// 	skellyresults.loading = false;					console.log('yipee');

					// 	})
					// 	.catch(() => {
					// 		Object.assign(skellyresults, { status: 500, loading: false });
					// })
					// .finally(() => {
					// 	resetpls++;
					// 	});
				});
			Promise.resolve(initial.more_match_ids)
				.then((result) => {
					if (result != undefined) {
						skellyresults.match_ids = [
							...(skellyresults.loading ? [] : skellyresults.match_ids),
							...result.match_ids
						];
						skellyresults.loading = false;
					}

					// console.log('yipee2');
				})
				.catch(() => {
					Object.assign(skellyresults, { status: 500, loading: false });
				})
				.finally(() => {
					resetpls++;
					// shouldshow = 0
				});

			// 	Promise.resolve(initial.more_match_ids)
			// 	.then((result) => {
			// 		if (result != undefined){
			// 			skellyresults.match_ids = [...skellyresults.match_ids,...result.match_ids]

			// 		}

			// 		console.log('yipee2');
			// 	})
			// 	.catch(() => {
			// 		Object.assign(skellyresults, { status: 500, loading: false });
			// })
			// .finally(() => {
			// 	resetpls++;
			// 	});
			// Promise.resolve(initial.profile)
			// 	.then((result) => {
			// 		Object.assign(skellyresults, result, { loading: false });
			// 	})
			// 	.catch(() => {
			// 		Object.assign(skellyresults, { status: 500, loading: false });
			// 	});
		});
	}
	// console.log(skellyresults.status);
	let shouldshow: number = $state(0);

	async function toggleMatch(button: HTMLButtonElement, index: number, match: matchdata | null) {
		const opening = selected !== index;

		if (selected !== null) {
			selected = null;
			// Let the grid reflow before measuring the clicked banner's row.
			await tick();
		}

		if (opening) {
			const clickedTop = button.getBoundingClientRect().top;
			const rowsAbove = new Set<number>();
			for (const card of matchGrid.querySelectorAll(':scope > div > button')) {
				const top = card.getBoundingClientRect().top;
				if (top < clickedTop) rowsAbove.add(top);
			}
			rowoverride = rowsAbove.size + 1;
			selected = index;
			matchthing = match ?? undefined;
			await tick();
		}

		button.scrollIntoView({ block: 'nearest', inline: 'nearest' });
	}

	async function loadmore(stateChanger: StateChanger) {
		// console.log("tried to load more",resetpls)

		if (shouldshow >= skellyresults.match_ids.length) {
			// console.log("here")
			stateChanger.complete();
			return;
		}
		shouldshow += Math.min(5, skellyresults.match_ids.length - shouldshow);
		// const gen = reloadKey;
		// const justloaded: {statuscode:number,videos:Array<Video>} =
		// 	await morevideos({ mostrecentindex: videos.at(-1)?.id ?? -1, filters: activeFilters })
		// if (gen !== reloadKey) return; // filters changed mid-flight; drop stale page
		// if (justloaded.statuscode == 200){
		// 	if (justloaded.videos.length == 0){

		// 	return
		// }
		// extra = [...extra,...justloaded.videos]
		stateChanger.loaded();
		// return
	}
</script>

<!-- {skellyresults.match_ids.length} -->
<Profile {account_id} />
<div class="externalwebsiteholder">
	<a class="externalwebsite loglink" href={`/user/${account_id}/badwords`}
		>Bad words
		<!-- <img
						src={`https://avatars.fastly.steamstatic.com/${personresults.avatar}_full.jpg`}
						class="bigblurext"
						alt=""
					/> -->
	</a>
	<a
		class="externalwebsite loglink"
		href={skellyresults.data.length ? skellyresults.data[0].profileurl : `https://steamcommunity.com/profiles/${BigInt(account_id) + 76561197960265728n}`}
		target="_blank"
		style="background-color: rgba(26, 109, 255,0.2)"
		>Steam
		<!-- <img
						src={`https://avatars.fastly.steamstatic.com/${personresults.avatar}_full.jpg`}
						class="bigblurext"
						alt=""
					/> -->
	</a>
	<a
		style="background-color: rgba(20, 255, 159,0.2)"
		class="externalwebsite loglink"
		href={`https://statlocker.gg/profile/${account_id}/`}
		target="_blank"
		>Statlocker
		<!-- <img
						src={`https://avatars.fastly.steamstatic.com/${personresults.avatar}_full.jpg`}
						class="bigblurext"
						alt=""
					/> -->
	</a>
	<a
		class="externalwebsite loglink"
		style="background-color: rgba(250, 68, 84,0.2)"
		href={`https://deadlock-api.com/tracker/players/${account_id}/`}
		target="_blank"
		>Deadlock API
		<!-- <img
						src={`https://avatars.fastly.steamstatic.com/${personresults.avatar}_full.jpg`}
						class="bigblurext"
						alt=""
					/> -->
	</a>
</div>
<Playedwith {account_id}/>
<div class = "playedwithholderholder">
Matches
<div class="matchholder" bind:this={matchGrid}>
	{#each skellyresults.match_ids.slice(0, shouldshow) as match_id, i}
		<div
			class="contentsdisplay matchholder"
			class:selcetedmatch={selected === i}
			style={selected === i ? `grid-row-start:${rowoverride}; grid-row-end:${rowoverride}` : ''}
		>
			<!-- <div class="datedivide"></div> -->
			<Matchbanner
				{match_id}
				{account_id}
				onclick={(event, match) => toggleMatch(event.currentTarget, i, match)}
				selected={selected === i}
			/>
			{#if selected === i && matchthing}
				<div class="iamwide">
				<a
						// style=" writing-mode: vertical-rl; text-align: center;"
						class="externalwebsite loglink"
						href={`	/match/${match_id}?account_id=${account_id}`}
						// target="_blank"
					>
						Match view
						<!-- <img
						src={`https://avatars.fastly.steamstatic.com/${personresults.avatar}_full.jpg`}
						class="bigblurext"
						alt=""
					/> -->
					</a>
					<a
						style="background-color: rgba(20, 255, 150, 0.2);"
						class="externalwebsite loglink"
						href={`https://statlocker.gg/profile/${account_id}/matches/${match_id}`}
						target="_blank"
					>
						Statlocker
						<!-- <img
						src={`https://avatars.fastly.steamstatic.com/${personresults.avatar}_full.jpg`}
						class="bigblurext"
						alt=""
					/> -->
					</a>
					
						<a
						style="background-color: rgba(255, 200, 50, 0.2);"
						class="externalwebsite loglink"
						href={`	https://buildlocker.gg/builds/build/${await getbuild(match_id)}`}
						target="_blank"
					>
						Buildlock
						<!-- <img
						src={`https://avatars.fastly.steamstatic.com/${personresults.avatar}_full.jpg`}
						class="bigblurext"
						alt=""
					/> -->
					</a>
				</div>

				<div class="chatmessageholder">
					<Iwanttorenderchatmessages {account_id} {match_id} {matchthing} />
				</div>
			{/if}
		</div>
	{/each}
</div>
</div>
<!-- {#if initial.promise && !resetpls}
	<div role="status">Fetching matches</div>
{:else} -->
<InfiniteLoading
	on:infinite={(event) => loadmore(event.detail)}
	distance={1000}
	identifier={resetpls}
>
	<svelte:fragment slot="spinner">
		<span role="status">Fetching matches</span>
	</svelte:fragment>
</InfiniteLoading>
<!-- {/if} -->

<svelte:head>
	{#if skellyresults.status == 200}
		<meta
			property="og:title"
			content={`Deadlock messages for ${skellyresults.data[0].personaname}`}
		/>
		<meta
			name="twitter:title"
			content={`Deadlock messages for ${skellyresults.data[0].personaname}`}
		/>
		<meta
			name="description"
			content={`${skellyresults.data[0].personaname} has ${skellyresults.match_ids.length || 'no'} logged match${!(skellyresults.match_ids.length - 1) ? '' : 'es'}`}
		/>
		<meta
			name="og:description"
			content={`${skellyresults.data[0].personaname} has ${skellyresults.match_ids.length || 'no'} logged match${!(skellyresults.match_ids.length - 1) ? '' : 'es'}`}
		/>
		<meta
			name="twitter:description"
			content={`${skellyresults.data[0].personaname} has ${skellyresults.match_ids.length || 'no'} logged match${!(skellyresults.match_ids.length - 1) ? '' : 'es'}`}
		/>
		<meta
			property="og:image"
			content={(skellyresults.data[0].avatar &&
				`https://avatars.fastly.steamstatic.com/${skellyresults.data[0].avatar}_full.jpg`) ||
				`https://avatars.fastly.steamstatic.com/fef49e7fa7e1997310d705b2a6158ff8dc1cdfeb_full.jpg`}
		/>
		<meta
			name="twitter:image"
			content={(skellyresults.data[0].avatar &&
				`https://avatars.fastly.steamstatic.com/${skellyresults.data[0].avatar}_full.jpg`) ||
				`https://avatars.fastly.steamstatic.com/fef49e7fa7e1997310d705b2a6158ff8dc1cdfeb_full.jpg`}
		/>
		<meta name="twitter:card" content="summary_large_image" />
		<meta property="og:type" content="website" />
		<meta property="og:url" content={page.url.href} />
	{/if}
</svelte:head>

<!-- <svelte:head>
	<title>{statuscode === 200 ? personresults.currentusername : 'LexiSlurs'}</title>

	{#if statuscode === 200}
		<meta
			name="description"
			content={`${personresults.currentusername} has ${personresults.badwords || 'no'} bad word${!(personresults.badwords - 1) ? '' : 's'}`}
		/>
		<meta
			property="og:description"
			content={`${personresults.currentusername} has sent ${personresults.badwords || 'no'} bad word${!(personresults.badwords - 1) ? '' : 's'}`}
		/>
		<meta property="og:image" content={`/${personresults.steam64}/wordcloud`} />
		<meta
			name="twitter:description"
			content={`${personresults.currentusername} has sent ${personresults.badwords || 'no'} bad word${!(personresults.badwords - 1) ? '' : 's'}`}
		/>
		<meta name="twitter:image" content={`/${personresults.steam64}/wordcloud`} />
	{:else if statuscode === 404}
		<meta name="description" content="User not found" />
		<meta property="og:description" content="User not found" />
		<meta property="og:image" content={`${page.url.origin}/logo.png`} />
		<meta name="twitter:description" content="User not found" />
		<meta name="twitter:image" content={`${page.url.origin}/logo.png`} />
	{:else}
		<meta name="description" content="Error finding information" />
		<meta property="og:description" content="Error finding information" />
		<meta property="og:image" content={`${page.url.origin}/logo.png`} />
		<meta name="twitter:description" content="Error finding information" />
		<meta name="twitter:image" content={`${page.url.origin}/logo.png`} />
	{/if}

	<meta property="og:type" content="website" />
	<meta property="og:url" content={getsteamurl(page.url.href, false)} />
	<meta property="og:title" content="LexiSlurs" />


	<meta name="twitter:card" content="summary_large_image" />
	<meta name="twitter:title" content="LexiSlurs" />
</svelte:head> -->
