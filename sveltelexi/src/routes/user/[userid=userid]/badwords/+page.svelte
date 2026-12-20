<script lang="ts">
	// let { data } = $props();
	// import {}
	// import './Pageold.css';
	import '$lib/morestuff/chat-message.css';
	import '../Page.css';
	import Profile from '$lib/morestuff/profile.svelte';
	import { usewsstore } from '$lib/morestuff/websocketsearch';
	import { ChatMessage } from '$lib/morestuff/const.svelte';
	// import Matchbanner from '$lib/morestuff/matchbanner.svelte';
	// import Iwanttorenderchatmessages from '$lib/morestuff/iwanttorenderchatmessages.svelte';
	// import { getmatchids } from '$lib/remote/data.remote';
	import { page } from '$app/state';
	// import type { matchdata, Playerdeadlock } from '$lib/morestuff/types';
	// import InfiniteLoading, { type StateChanger } from 'svelte-infinite-loading';
	import { createSubscriber } from 'svelte/reactivity';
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

	let messages = $derived.by(() => {
		trackStore();
		return usewsstore.getState().messages;
	});
	let account_id = $derived(parseInt((page.params.userid ??= '')));
	function getRandomInt(max:number) {
  return Math.floor(Math.random() * max);
}
</script>

<Profile {account_id} />
<div class="chatrenderer">
	{#each messages as message, i}
		<!-- {JSON.stringify(message)} -->
		<!-- <div style="width:100%;height:100%"> -->
		{@const sizeneeded=Math.floor(message.text.length/15)-1}
		{@const ratio = getRandomInt(2)}
		<span class="deadlock-chat deadlockbigchat" style={` grid-column:span ${ratio+1+sizeneeded};grid-row:span ${2-ratio+Math.min(sizeneeded,0)}; transform: translate(${getRandomInt(2)*0+1-1}px,${getRandomInt(2)*0+1-1}px)`} class:allchat={message.all_chat}>{message.text}

				{#if message.isbad}
			<img class="corrupted" src="https://assets-bucket.deadlock-api.com/assets-api-res/images/shop/corrupted_items/item_frame_corrupted.png" alt=""/>
		{/if}
		</span>

		<!-- </div> -->
	{/each}
</div>
