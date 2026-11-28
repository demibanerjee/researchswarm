import { createRoot } from 'react-dom/client'
import catalog from '../../data/opportunities.json'
import metrics from '../../data/metrics.json'
import './style.css'

function Foundation() {
  return <main className="mx-auto max-w-3xl px-6 py-16">
    <header><p className="eyebrow">ResearchSwarm / Development preview</p>
      <h1>Opening paths to academic research.</h1>
      <p>ResearchSwarm is being built to discover and verify academic opportunities across disciplines and countries.</p>
    </header>
    <section aria-labelledby="catalog"><h2 id="catalog">Discovery record</h2>
      <dl><dt>Published opportunities</dt><dd>{catalog.opportunities.length}</dd>
      <dt>Last successful run</dt><dd>{metrics.last_successful_run ?? 'No recorded run'}</dd></dl>
    </section>
    <footer>Founded by Debasmita Banerjee · CREOL, University of Central Florida</footer>
  </main>
}
createRoot(document.getElementById('root')!).render(<Foundation />)
