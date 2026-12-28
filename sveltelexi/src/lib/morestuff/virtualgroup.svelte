<script lang="ts">
	import type { Snippet } from 'svelte';

	let { estimatedHeight, children }: { estimatedHeight: number; children: Snippet } = $props();
	let mounted = $state(false);
	let measurement = $state<{ height: number; estimate: number }>();
	const placeholderHeight = $derived(
		measurement?.estimate === estimatedHeight ? measurement.height : estimatedHeight
	);

	function observe(node: HTMLElement) {
		if (typeof IntersectionObserver === 'undefined') {
			mounted = true;
			return;
		}

		const observer = new IntersectionObserver(
			(entries) => {
				const entry = entries.at(-1);
				if (!entry) return;

				if (entry.isIntersecting) {
					mounted = true;
				} else if (mounted) {
					measurement = { height: entry.boundingClientRect.height, estimate: estimatedHeight };
					mounted = false;
				}
			},
			{ rootMargin: '800px 0px' }
		);
		observer.observe(node);
		return { destroy: () => observer.disconnect() };
	}
</script>

<div use:observe style:height={mounted ? undefined : `${placeholderHeight}px`}>
	{#if mounted}
		{@render children()}
	{/if}
</div>
