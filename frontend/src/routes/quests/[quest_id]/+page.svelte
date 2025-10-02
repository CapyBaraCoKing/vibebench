<script>
  import { onMount } from 'svelte';
  import { page } from '$app/stores';
  import Spinner from '$lib/Spinner.svelte';

  /** @type {import('./$types').PageData} */
  let quest = null;
  let runs = [];
  let error = null;
  let isLoading = true;

  const questId = $page.params.quest_id;

  onMount(async () => {
    try {
      // Fetch quest details (by filtering the main list - a dedicated endpoint would be better later)
      const questsResponse = await fetch('http://127.0.0.1:8000/quests');
      if (!questsResponse.ok) throw new Error('Failed to fetch quests.');
      const allQuests = await questsResponse.json();
      quest = allQuests.find(q => q.id === questId);
      if (!quest) throw new Error('Quest not found.');

      // Fetch runs for this quest
      const runsResponse = await fetch(`http://127.0.0.1:8000/quests/${questId}/runs`);
      if (!runsResponse.ok) throw new Error('Failed to fetch runs.');
      runs = await runsResponse.json();

    } catch (e) {
      error = e.message;
      console.error(e);
    } finally {
      isLoading = false;
    }
  });
</script>

<svelte:head>
  <title>VibeBench - {quest ? quest.title : 'Quest'}</title>
</svelte:head>

<main>
  <a href="/" class="back-link">&larr; Back to All Quests</a>

  {#if error}
    <div class="error">
      <h2>Could not load quest data</h2>
      <p>{error}</p>
    </div>
  {:else if isLoading}
    <Spinner />
  {:else if !quest}
    <div class="error">
      <h2>Quest Not Found</h2>
      <p>Could not find a quest with the ID '{questId}'.</p>
    </div>
  {:else}
    <header>
      <h1>{quest.title}</h1>
      <p>{quest.description}</p>
      <a href={`/runs/new?quest_id=${quest.id}`} class="run-button">Start New Run</a>
    </header>

    <div class="leaderboard">
      <h2>Leaderboard</h2>
      {#if runs.length === 0}
        <p>No runs have been recorded for this quest yet.</p>
      {:else}
        <table>
          <thead>
            <tr>
              <th>Run ID</th>
              <th>Status</th>
              <th>Loadout</th>
              <th>Execution Time (ms)</th>
              <th>Completed At</th>
            </tr>
          </thead>
          <tbody>
            {#each runs as runResult (runResult.run.id)}
              <tr
                class="run-row"
                tabindex="0"
                on:click={() => window.location.href = `/runs/${runResult.run.id}`}
                on:keydown={(e) => { if (e.key === 'Enter' || e.key === ' ') { window.location.href = `/runs/${runResult.run.id}`; } }}
              >
                <td><span class="run-id">{runResult.run.id.substring(0, 8)}...</span></td>
                <td><span class="status {runResult.run.status}">{runResult.run.status}</span></td>
                <td>{runResult.run.loadout_id}</td>
                <td>{runResult.result ? runResult.result.metrics.execution_ms : 'N/A'}</td>
                <td>{new Date(runResult.run.completed_at).toLocaleString()}</td>
              </tr>
            {/each}
          </tbody>
        </table>
      {/if}
    </div>
  {/if}
</main>

<style>
  :global(body) {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, 'Open Sans', 'Helvetica Neue', sans-serif;
    background-color: #1a1a1a;
    color: #f0f0f0;
    margin: 0;
    padding: 2rem;
  }

  main {
    max-width: 960px;
    margin: 0 auto;
  }

  .back-link {
    color: #a37cff;
    text-decoration: none;
    margin-bottom: 2rem;
    display: inline-block;
  }

  header {
    text-align: center;
    margin-bottom: 3rem;
    padding: 2rem;
    background-color: #2a2a2a;
    border: 1px solid #444;
    border-radius: 8px;
  }

  header h1 {
    font-size: 2.5rem;
    color: #a37cff;
  }

  .run-button {
    display: inline-block;
    background-color: #8a5cff;
    color: white;
    padding: 0.75rem 1.5rem;
    border-radius: 5px;
    text-decoration: none;
    font-weight: bold;
    transition: background-color 0.2s ease;
    margin-top: 1rem;
  }

  .run-button:hover {
    background-color: #a37cff;
  }

  .leaderboard {
    margin-top: 2rem;
  }

  .leaderboard h2 {
    color: #c5a9ff;
  }

  table {
    width: 100%;
    border-collapse: collapse;
    margin-top: 1rem;
  }

  th, td {
    padding: 1rem;
    text-align: left;
    border-bottom: 1px solid #444;
  }

  th {
    color: #ccc;
  }

  .run-row {
    cursor: pointer;
    transition: background-color 0.2s ease;
  }

  .run-row:hover {
    background-color: #2f2f2f;
  }

  .run-id {
    font-family: monospace;
    font-size: 0.9rem;
  }

  .status {
    padding: 0.25rem 0.5rem;
    border-radius: 4px;
    font-weight: bold;
    text-transform: uppercase;
    font-size: 0.8rem;
  }

  .status.success {
    background-color: #1e3a2b;
    color: #8fcca0;
  }

  .status.failed {
    background-color: #402020;
    color: #ff9a9a;
  }

  .status.running, .status.pending {
    background-color: #3b3b3b;
    color: #e0e0e0;
  }
</style>