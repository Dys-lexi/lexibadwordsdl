<script lang="ts">

	import { page, navigating } from '$app/state';
	import './Layout.css';
  import faviconUrl from '$lib/images/logosmall.png';
  	import { onMount } from 'svelte';
	import { Logo,deadLogo } from "$lib/morestuff/const.svelte";
	let { children ,data} = $props();
	let { temp,randomnumber } = $derived(data);
    import { usewsstore } from '$lib/morestuff/websocketsearch';
    $effect(() => {
        usewsstore.setState({ likerCookieHash: data.likerCookieHash });
    });
    onMount(() => {
        document.cookie = 'client=true; Path=/; SameSite=Strict;maxAge=604800';
        const { connect, disconnect } = usewsstore.getState();
    connect();
    return disconnect;
  })


</script>
  <div style="display:none">hi alix</div>
<style>
	
</style>

      <div
        class="mainthing"
      >
        <div class="titlebar">
          {@render deadLogo(randomnumber)}
          <h1 style = "margin: 0px">lexi's deadlock chat stuff</h1>
          
        </div>
        <!-- {#if navigating.to}
          owag
        	{:else} -->
        {@render children()}
        <!-- {/if} -->
      </div>
 
  
      				{#await temp}
 {" "}
				{:then temp}
        {#if temp.statuscode == 200}
        
        <a
          class="Iwantthisinthetopright"
          href="https://sans.xixya.com"
          title={temp.lastupdate
            ? `Last updated at ${new Date(Number(temp.lastupdate) * 1000).toLocaleString()}`
            : undefined}
        >
        It is {temp.temp.toLocaleString()}°C in Allusive's room</a>
        {/if}
        	{:catch error}
          {" "}
				{/await}


  <svelte:head>
	<title>LexiDeadlock</title>

	  <link rel="icon" href={faviconUrl} />
  </svelte:head>
