import {lazy,Suspense,useEffect} from 'react'
import {useLocale} from '../locales'
import {useFarmExperience,type FarmAction} from '../services/farmExperience'
import ConnectionStatus from './ConnectionStatus'

const HomeRecords=lazy(()=>import('./HomeRecords'))
const shortcuts=[
  {title:'Plan crops',symbol:'✣',detail:'Planning',farm:'plan'},
  {title:'Check crop health',symbol:'◈',detail:'Monitoring',route:'disease'},
  {title:'Plan water',symbol:'◒',detail:'Cultivation',route:'weather'},
  {title:'Compare selling options',symbol:'⇄',detail:'Selling',route:'selling'},
  {title:'Add expense',symbol:'＋',detail:'Financial review',farm:'expenses'},
  {title:'Record harvest',symbol:'↳',detail:'Harvest',farm:'stock'},
] as const
const season=[
  ['Planning','farm'],['Cultivation','farm'],['Monitoring','weather'],['Harvest','farm'],
  ['Selling','selling'],['Financial review','farm'],['Next season','knowledge'],
]
export default function FarmerHome(){
  const {t}=useLocale()
  const session=useFarmExperience()
  useEffect(()=>session.refresh(),[session.refresh])
  return <div className="farmer-home">
    <section className="farm-hero" aria-labelledby="home-intro">
      <div className="hero-copy">
        <p className="hero-context">{t('Your farm at a glance')}</p>
        <h2 id="home-intro">{session.status==='owned'&&session.overview?
          t('Good to see you, {name}',{name:session.overview.profile.display_name}):t('Plan your next farm decision')}</h2>
        <p>{t('Start with your crop, check the season, and compare options before you act.')}</p>
        <div className="home-action-row">
          <a className="home-primary" href="#farm">{t('Open My Farm')} <span aria-hidden="true">→</span></a>
          <a className="home-hero-link" href="#market">{t('Compare mandi prices')}</a>
        </div>
      </div>
      <div className="farm-landscape" aria-hidden="true"><i/><i/><i/><i/></div>
    </section>
    {session.status==='owned'&&session.overview&&<Suspense fallback={<p role="status">{t('My Farm')}…</p>}><HomeRecords key={session.overview.profile.id}/></Suspense>}
    {session.status==='error'&&<p role="status" className="section-state">{t('Farm records could not load.')}
      {' '}<button type="button" onClick={session.refresh}>{t('Retry')}</button></p>}
    <section className="season-trail" aria-labelledby="lifecycle-title">
      <h2 id="lifecycle-title">{t('Season at a glance')}</h2>
      <ol>{season.map(([label,route])=><li key={label}><a href={'#'+route}>{t(label)}</a></li>)}</ol>
    </section>
    <div className="home-grid">
      <section className="home-tasks" aria-labelledby="quick-title">
        <h2 id="quick-title">{t('Common tasks')}</h2>
        <ul>{shortcuts.map(item=><li key={item.title}>
          {'route' in item
            ? <a className="quick-card" href={'#'+item.route}><span aria-hidden="true">{item.symbol}</span><strong>{t(item.title)}</strong><b aria-hidden="true">↗</b></a>
            : <button type="button" className="quick-card" onClick={()=>session.open(item.farm as FarmAction)}>
              <span aria-hidden="true">{item.symbol}</span><strong>{t(item.title)}</strong><b aria-hidden="true">↗</b></button>}
        </li>)}</ul>
        {session.status!=='owned'&&<p>{t('Tools stay available without a farmer account.')}</p>}
      </section>
      <aside className="home-side">
        <section className="home-side-card"><h2>{t('Weather availability')}</h2>
          <p>{t('Live weather is disabled. Open Weather to check the dated Pune replay.')}</p>
          <a href="#weather">{t('Weather and crop risk')} <span aria-hidden="true">↗</span></a>
        </section>
        <ConnectionStatus/>
      </aside>
    </div>
  </div>
}
