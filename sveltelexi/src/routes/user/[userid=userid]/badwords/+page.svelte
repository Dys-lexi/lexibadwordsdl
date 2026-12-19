<script lang="ts">
	// let { data } = $props();
	// import {}
	// import './Pageold.css';
	import '../Page.css';
	import Profile from '$lib/morestuff/profile.svelte';
	import { usewsstore } from '$lib/morestuff/websocketsearch';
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
	import type { PageData } from './$types';
	// let { data }: { data: PageData } = $props();
	const { connect, disconnect, getchatmessagesforaccount } = usewsstore.getState();

	$effect(() => {
		

		connect();
		getchatmessagesforaccount(account_id,false);
	});

	const trackStore = createSubscriber((update) => usewsstore.subscribe(update));

	let messages = $derived.by(() => {
		trackStore();
		return usewsstore.getState().messages;
	});
	let account_id = $derived(parseInt((page.params.userid ??= '')));
</script>
<Profile account_id={account_id}/>
{#each messages as message,i}
	{JSON.stringify(message)}
{/each}
