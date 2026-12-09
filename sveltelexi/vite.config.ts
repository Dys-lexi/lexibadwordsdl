import adapter from '@sveltejs/adapter-node';
import { sveltekit } from '@sveltejs/kit/vite';
import { defineConfig } from 'vite';

export default defineConfig({
	css: {
		postcss: {
			plugins: [
				{
					postcssPlugin: 'font-stack-definitions',
					Once(root, { rule }) {
						const stacks = rule({ selector: ':root' });
						root.walkAtRules('define', (definition) => {
							const match = /^([\w-]+):\s*(.+)$/.exec(definition.params);
							if (!match) throw definition.error('Expected @define name: font stack;');

							const [, name, value] = match;
							stacks.append({ prop: `--${name}`, value, source: definition.source });
							definition.remove();
						});
						if (stacks.nodes.length) root.append(stacks);
					}
				}
			]
		}
	},
	plugins: [
		sveltekit({
			experimental: {
			remoteFunctions: true
		},
			compilerOptions: {
				experimental: {
			async: true
		},
				// Force runes mode for the project, except for libraries. Can be removed in svelte 6.
				runes: ({ filename }) =>
					filename.split(/[/\\]/).includes('node_modules') ? undefined : true
			},

			// adapter-auto only supports some environments, see https://svelte.dev/docs/kit/adapter-auto for a list.
			// If your environment is not supported, or you settled on a specific environment, switch out the adapter.
			// See https://svelte.dev/docs/kit/adapters for more information about adapters.
			adapter: adapter()
		})
	]
});
