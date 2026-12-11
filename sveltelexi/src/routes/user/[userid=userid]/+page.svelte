<script lang="ts">
	// let { data } = $props();
	// import {}
	import './Page.css';
	import Profile from '$lib/morestuff/profile.svelte';
	import Matchbanner from '$lib/morestuff/matchbanner.svelte';
	import { getmatchids } from '$lib/remote/data.remote';
	import { page } from '$app/state';

	import InfiniteLoading, { type StateChanger } from 'svelte-infinite-loading';
	import { onMount } from 'svelte';
	import { untrack } from 'svelte';
	// import { search } from '$lib/remote/data.remote';
	// let person = await(search({name:page.params.userid??= "",querycount:10,strict:true}))
	import type { PageData } from './$types';
	let { data }: { data: PageData } = $props();
	// let output = $derived(data.match_ids);
	const skellyresults = $state({
		match_ids: [] as number[],
		actualmatches: [] as Record<number, number>,
		loading: true,
		status: 570
	});

	let resetpls = $state(0);
	const initial = untrack(() => data);

	if (!initial.promise) {
		// console.log("woa here")
		Object.assign(skellyresults, initial.match_ids, initial.profile, { loading: false });
		// skellyresults = $derived({...skellyresults,loading:false})
		// console.log(skellyresults)
		// console.log(initial)
	} else {
		// console.log("sob here")
		onMount(() => {
			Promise.resolve(initial.match_ids)
				.then((result) => {
				skellyresults.match_ids = [...skellyresults.match_ids,...result.match_ids]
				skellyresults.loading = false;					console.log('yipee');
				
				})
				.catch(() => {
					Object.assign(skellyresults, { status: 500, loading: false });
			})
			.finally(() => {
				resetpls++;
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
					if (result != undefined){
						skellyresults.match_ids = [...skellyresults.match_ids,...result.match_ids]

					}

					console.log('yipee2');
				})
				.catch(() => {
					Object.assign(skellyresults, { status: 500, loading: false });
			})
			.finally(() => {
				resetpls++;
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
	console.log(skellyresults.status);
	let shouldshow: number = $state(0);

	async function loadmore(stateChanger: StateChanger) {
		// console.log("tried to load more",resetpls)

		if (shouldshow >= skellyresults.match_ids.length) {
			// console.log("here")
			stateChanger.complete();
			return;
		}
		shouldshow+=Math.min(2,skellyresults.match_ids.length-shouldshow)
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
	<Profile account_id={parseInt(page.params.userid??= "")}  />

<div class="matchholder">
	{#each skellyresults.match_ids.slice(0, shouldshow) as match_id, i}
		<!-- <div class="match">{match_id} -->

<Matchbanner match_id ={match_id} account_id={parseInt(page.params.userid??= "")}/>

		<!-- </div> -->
	{/each}
</div>
{#if initial.promise && !resetpls}
	<div role="status">Fetching matches</div>
{:else}
	<InfiniteLoading
		on:infinite={(event) => loadmore(event.detail)}
		distance={900}
		identifier={resetpls}
	>
		<svelte:fragment slot="spinner">
			<span role="status">Fetching matches</span>
		</svelte:fragment>
	</InfiniteLoading>
{/if}

<svelte:head>
	<meta property="og:title" content={`LexiSlurs${skellyresults.status}`} />
</svelte:head>

<!-- <svelte:head>
	<title>{statuscode === 200 ? personresults.currentusername : 'LexiSlurs'}</title>

	{#if statuscode === 200}
		<meta
			name="description"
			content={`${personresults.currentusername} has sent ${personresults.badwords || 'no'} bad word${!(personresults.badwords - 1) ? '' : 's'}`}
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
