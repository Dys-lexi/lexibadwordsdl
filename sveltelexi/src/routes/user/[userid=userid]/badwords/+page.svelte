<script lang="ts">
	// let { data } = $props();
	// import {}
	// import './Pageold.css';
	import VirtualGroup from '$lib/morestuff/virtualgroup.svelte';
	import Vote from '$lib/morestuff/vote.svelte';
	import '$lib/morestuff/chat-message.css';
	import { onMount, tick, untrack } from 'svelte';

		import type {  Playerdeadlock } from '$lib/morestuff/types';

	import '../Page.css';
		const skellyresults = $state({
		match_ids: [] as number[],
		actualmatches: [] as Record<number, number>,
		loading: true,
		status: 570,
		data: [] as Playerdeadlock[]
	});
	import InfiniteLoading, { type StateChanger } from 'svelte-infinite-loading';
	import Mosaic from '$lib/morestuff/moasicmessage.svelte';
	import Profile from '$lib/morestuff/profile.svelte';
	import { usewsstore } from '$lib/morestuff/websocketsearch';
	import { ChatMessage } from '$lib/morestuff/const.svelte';
	import type { chatmessage, matchdata } from '$lib/morestuff/types';
	import { goto } from '$app/navigation';

	// import Matchbanner from '$lib/morestuff/matchbanner.svelte';
	// import Iwanttorenderchatmessages from '$lib/morestuff/iwanttorenderchatmessages.svelte';
	// import { getmatchids } from '$lib/remote/data.remote';
	import { page } from '$app/state';
	let resetpls = $state(9999990);
	// import type { matchdata, Playerdeadlock } from '$lib/morestuff/types';
	// import InfiniteLoading, { type StateChanger } from 'svelte-infinite-loading';
	import { createSubscriber } from 'svelte/reactivity';
		import type { PageData } from './$types';

		let { data }: { data: PageData } = $props();
			const initial = untrack(() => data);

if (!initial.promise) {
		// console.log("woa here")
		// console.log(initial)
		Object.assign(skellyresults, initial.match_ids, initial.profile, { loading: false });
		// console.log(skellyresults);
		// skellyresults = $derived({...skellyresults,loading:false})
		// console.log(skellyresults)
		// console.log(initial)
	}
	// let rowoverride = $state(0);
	// import { search } from '$lib/remote/data.remote';
	// let person = await(search({name:page.params.userid??= "",querycount:10,strict:true}))
	// import type { PageData } from './$types';
	// let { data }: { data: PageData } = $props();
	const { connect, disconnect, getchatmessagesforaccount } = usewsstore.getState();

	$effect(() => {
		connect();
		getchatmessagesforaccount(account_id, false);
	});

	const trackStore = createSubscriber((update) => usewsstore.subscribe(update));
	let shouldshow: number = $state(999999990);
	let messages = $derived.by(() => {
		trackStore();

		return usewsstore.getState().messages;
	});
	let isdone = $derived.by(() => {
		trackStore();

		return usewsstore.getState().isdone;
	});
	let previousLength: number | undefined;

	$effect(() => {
		const length = messages.length;

		if (previousLength !== undefined && length !== previousLength) {
			resetpls++;
		}

		previousLength = length;
	});

	let account_id = $derived(parseInt((page.params.userid ??= '')));
	let gridWidth = $state(0);
	// .chatrenderer fits at least two columns, then adds a 50px track and 4px gap per column.
	const totalcolumns = $derived(Math.max(2, Math.floor((gridWidth + 4) / 54)));

	async function loadmore(stateChanger: StateChanger) {
		// console.log("tried to load more",resetpls)

		if (shouldshow >= messages.length) {
			// console.log("here")
			stateChanger.complete();
			return;
		}
		shouldshow += 30;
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
	// const sizes = new WeakMap<chatmessage, MosaicSize>();
	// const visibleMessages = $derived(messages.slice(0, shouldshow));
	const batchSize = 100;
	const multireadnerthingysize = 500;
	// const cutoff = $derived(visibleMessages.length - (visibleMessages.length % batchSize));
	let hoveredMessageKey = $state<string | null>(null);

	function messageCellCount(text: string) {
		return Math.max(1, Math.ceil(text.length / (text.length < 40 ? 9 : 13)));
	}
</script>

<Profile {account_id} />
{#snippet renderer(batch: chatmessage[])}
	<div class="chatrenderer autohider">
		{#each batch as message (message)}
			<Mosaic
				{message}
				// rowheight={sizes.get(message)}
			/>
		{/each}
	</div>
{/snippet}
{#snippet renderer2(batch: chatmessage[])}
	<div class="chatrenderer">
		{#each batch as message, i}
			{@render Othermessage(message, i)}
		{/each}
	</div>
{/snippet}

{#snippet Othermessage(message: chatmessage, i: number)}
	{@const messageKey = `${message.match_id}:${message.chat_number}`}
	{@const sizeneeded = messageCellCount(message.text)}
	{@const seed = Math.imul(message.match_id, 31) ^ message.chat_number}
	{@const tileVariation = (Math.imul(seed, 0x9e3779b1) >>> 0) / 0x100000000}
	{@const fakecolumns = Math.max(
		1,
		Math.round(Math.sqrt(sizeneeded * 2 ** (tileVariation * 2 - 1)))
	)}
	{@const rows =
		i > multireadnerthingysize - 20
			? 1
			: Math.min(20, Math.ceil(sizeneeded / Math.min(fakecolumns, totalcolumns)))}
	{@const columns = Math.ceil(sizeneeded / rows)}
	<div
		style:grid-column={`span ${columns}`}
		style:grid-row={`span ${rows}`}
		class="autohider"
		role="presentation"
		style:position="relative"
		onmouseenter={() => {
			hoveredMessageKey = messageKey;
		}}
		onmouseleave={() => {
			if (hoveredMessageKey === messageKey) hoveredMessageKey = null;
		}}
	>
		<button
			onclick={async () => {
				await goto(`/match/${message.match_id}?account_id=${account_id}`);
			}}
			class="deadlock-chat deadlockbigchat autohider hoverdip"
			class:allchat={message.all_chat}
		>
			{message.text}

			{#if message.isbad}
				<img
					class="corrupted"
					src="https://assets-bucket.deadlock-api.com/assets-api-res/images/shop/corrupted_items/item_frame_corrupted.png"
					alt=""
				/>
			{/if}
		</button>
		<Vote ishovered={hoveredMessageKey === messageKey} {message} style=""/>
	</div>
{/snippet}

<div bind:clientWidth={gridWidth} style="display:flex;flex-direction: column;gap:3px">
	<!-- {#if cutoff > 0} -->
	{#each { length: Math.ceil(Math.min(messages.length, shouldshow) / multireadnerthingysize) } as _, group (`${account_id}:${group}`)}
		{@const start = group * multireadnerthingysize}
		{@const batch = messages.slice(start, Math.min(start + multireadnerthingysize, shouldshow))}
		{@const cells = batch.reduce((total, message) => total + messageCellCount(message.text), 0)}
		{@const estimatedHeight = Math.max(40, Math.ceil(cells / totalcolumns) * 44 - 4)}
		<VirtualGroup {estimatedHeight}>
			{@render renderer2(batch)}
		</VirtualGroup>
	{/each}
</div>
<!-- {/if} -->
<!-- {#if cutoff < visibleMessages.length}
	{@render renderer(visibleMessages.slice(cutoff))}
{/if} -->
<!-- <div class="chatrenderer"> -->
<!-- 

  -->

<!-- <div class="chatrenderer autohider">
    {#each messages.slice(0, shouldshow) as message}
      <Mosaic {message} />
   
  </div> -->

<!-- <InfiniteLoading
	on:infinite={(event) => loadmore(event.detail)}
	distance={300}
	identifier={resetpls}
>
	<svelte:fragment slot="spinner">
		<span role="status">Loading messages</span>
	</svelte:fragment>
</InfiniteLoading> -->
<!-- {/each}
</div> -->
<!-- </div> -->

<!-- {#snippet message(message:chatmessage)}
	
{/snippet} -->
{#if isdone}
	<h1>loaded all messages :)</h1>
{:else if !isdone && !(messages.length)}
	<h1>Loading</h1>
{/if}
<div style="height:500px;"></div>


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
