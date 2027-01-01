import { lazy, Suspense, useCallback, useEffect, useMemo, useState } from 'react'
import { BrowserRouter, NavLink, Route, Routes, useLocation, useNavigate, useParams } from 'react-router-dom'
import axios from 'axios'
import { Activity, Apple, ArrowDownRight, ArrowUpRight, Bell, Building2, CalendarDays, Check, CircleHelp, Coins, HeartPulse, Home, LogOut, Menu, Plus, Rabbit, RefreshCw, Search, Settings, ShieldCheck, Stethoscope, Warehouse, X } from 'lucide-react'
import './App.css'
import './Pages.css'

const LazyHistoryChart = lazy(() => import('./DashboardCharts.jsx').then(module => ({ default: module.HistoryChart })))
const LazySexDistribution = lazy(() => import('./DashboardCharts.jsx').then(module => ({ default: module.SexDistribution })))
function ChartLoading() { return <section className="panel chart-panel chart-loading"><span className="spinner"/>Chargement du graphique…</section> }
function HistoryChart(props) { return <Suspense fallback={<ChartLoading/>}><LazyHistoryChart {...props}/></Suspense> }
function SexDistribution(props) { return <Suspense fallback={<ChartLoading/>}><LazySexDistribution {...props}/></Suspense> }

const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api'
const http = axios.create({ baseURL: API_URL, headers: { 'Content-Type': 'application/json' } })
const tokenStore = {
  get: () => sessionStorage.getItem('lapins_token'),
  set: (value) => sessionStorage.setItem('lapins_token', value),
  clear: () => sessionStorage.removeItem('lapins_token'),
}
http.interceptors.request.use((config) => {
  const token = tokenStore.get()
  if (token) config.headers.Authorization = `Token ${token}`
  return config
})

const api = {
  dashboard: () => http.get('/dashboard/overview/'),
  dashboardHistory: () => http.get('/dashboard/history/'),
  list: (path, params) => http.get(path, { params }),
  create: (path, data) => http.post(path, data),
  update: (path, id, data) => http.patch(`${path}${id}/`, data),
  remove: (path, id) => http.delete(`${path}${id}/`),
  login: (pin) => http.post('/auth/login/', { pin }),
  setup: (pin, pin_confirmation) => http.post('/auth/setup/', { pin, pin_confirmation }),
  logout: () => http.post('/auth/logout/'),
}

const modules = [
  { label: 'Vue d’ensemble', to: '/', icon: Home },
  { label: 'Mon cheptel', to: '/rabbits', icon: Rabbit },
  { label: 'Cages', to: '/cages', icon: Warehouse },
  { label: 'Reproduction', to: '/breeding', icon: Activity },
  { label: 'Alimentation', to: '/feeding', icon: Apple },
  { label: 'Santé', to: '/health', icon: Stethoscope },
  { label: 'Finances', to: '/finance', icon: Coins },
  { label: 'Catégories financières', to: '/finance/categories', icon: Coins },
]

const configs = {
  rabbits: { title: 'Mon cheptel', singular: 'lapin', path: '/rabbits/', fields: [
    ['name', 'Nom', 'text'], ['sex', 'Sexe', 'select', [['male', 'Mâle'], ['female', 'Femelle'], ['unknown', 'Inconnu']]], ['breed', 'Race', 'text'], ['color', 'Couleur', 'text'], ['birth_date', 'Date de naissance', 'date'], ['origin', 'Origine', 'select', [['purchased', 'Acheté'], ['born', 'Né dans l’élevage'], ['other', 'Autre']]], ['acquisition_date', 'Date d’acquisition', 'date'], ['acquisition_cost', 'Coût d’acquisition (FCFA)', 'number'], ['status', 'Statut', 'select', [['active', 'Actif'], ['sold', 'Vendu'], ['deceased', 'Décédé'], ['missing', 'Disparu'], ['culled', 'Réformé']]], ['father', 'Père', 'number'], ['mother', 'Mère', 'number'], ['note', 'Notes', 'textarea'],
  ], columns: [['rabbit_code', 'Code'], ['name', 'Nom'], ['sex', 'Sexe'], ['breed', 'Race'], ['status', 'Statut'], ['latest_weight_grams', 'Poids (g)']] },
  buildings: { title: 'Bâtiments', singular: 'bâtiment', path: '/cages/buildings/', fields: [['name', 'Nom', 'text'], ['location', 'Emplacement', 'text'], ['description', 'Description', 'textarea'], ['is_active', 'Actif', 'checkbox']], columns: [['code', 'Code'], ['name', 'Nom'], ['location', 'Emplacement'], ['cage_count', 'Cages'], ['is_active', 'Actif']] },
  cages: { title: 'Cages', singular: 'cage', path: '/cages/cages/', fields: [['building', 'Bâtiment (ID)', 'number'], ['name', 'Nom', 'text'], ['status', 'Statut', 'select', [['actives', 'En service'], ['maintenance', 'En travaux'], ['unusable', 'Inutilisable']]], ['description', 'Description', 'textarea']], columns: [['code', 'Code'], ['name', 'Nom'], ['building_name', 'Bâtiment'], ['compartment_count', 'Compartiments'], ['current_occupancy', 'Occupants']] },
  compartments: { title: 'Compartiments', singular: 'compartiment', path: '/cages/compartments/', fields: [['cage', 'Cage (ID)', 'number'], ['name', 'Nom', 'text'], ['capacity', 'Capacité', 'number'], ['status', 'Statut', 'select', [['available', 'Disponible'], ['maintenance', 'En travaux'], ['unusable', 'Inutilisable']]], ['code', 'Code', 'readonly']], columns: [['code', 'Code'], ['name', 'Nom'], ['cage_name', 'Cage'], ['capacity', 'Capacité'], ['occupied_count', 'Occupés'], ['available_places', 'Places libres']] },
  assignments: { title: 'Affectations', singular: 'affectation', path: '/cages/assignments/', fields: [['rabbit', 'Lapin (ID)', 'number'], ['compartment', 'Compartiment (ID)', 'number'], ['reason', 'Motif', 'text'], ['notes', 'Notes', 'textarea']], columns: [['rabbit_code', 'Lapin'], ['cage_code', 'Cage'], ['started_at', 'Depuis'], ['is_current', 'En cours'], ['reason', 'Motif']] },
  cleanings: { title: 'Nettoyage des cages', singular: 'nettoyage', path: '/cages/cleanings/', fields: [['cage', 'Cage', 'number'], ['compartment', 'Compartiment', 'number'], ['cleaning_type', 'Intervention', 'select', [['cleaning', 'Nettoyage'], ['disinfection', 'Désinfection'], ['complete', 'Nettoyage et désinfection']]], ['observations', 'Observations', 'textarea']], columns: [['cage_code', 'Cage'], ['compartment_code', 'Compartiment'], ['cleaning_type', 'Intervention'], ['performed_at', 'Date'], ['observations', 'Observations']] },
  feeding: { title: 'Alimentation', singular: 'aliment', path: '/feeding/types/', fields: [['name', 'Nom', 'text'], ['description', 'Description', 'textarea'], ['minimum_stock', 'Stock minimum (kg)', 'number'], ['is_active', 'Actif', 'checkbox']], columns: [['name', 'Aliment'], ['current_stock', 'Stock (kg)'], ['minimum_stock', 'Seuil'], ['average_cost', 'Coût moyen'], ['is_low_stock', 'Stock faible']] },
  health: { title: 'Suivi sanitaire', singular: 'soin', path: '/health/records/', fields: [['rabbit', 'Lapin (ID)', 'number'], ['event_type', 'Type', 'select', [['vaccination', 'Vaccination'], ['treatment', 'Traitement'], ['consultation', 'Consultation'], ['deworming', 'Vermifugation'], ['illness', 'Maladie'], ['injury', 'Blessure'], ['other', 'Autre']]], ['title', 'Titre', 'text'], ['event_date', 'Date', 'date'], ['next_date', 'Prochaine date', 'date'], ['status', 'Statut', 'select', [['planned', 'Planifié'], ['completed', 'Terminé'], ['cancelled', 'Annulé']]], ['symptoms', 'Symptômes', 'textarea'], ['diagnosis', 'Diagnostic', 'textarea'], ['treatment', 'Traitement', 'textarea'], ['medication', 'Médicament', 'text'], ['dosage', 'Dosage', 'text'], ['veterinarian', 'Vétérinaire', 'text'], ['cost', 'Coût (FCFA)', 'number'], ['notes', 'Notes', 'textarea']], columns: [['rabbit_code', 'Lapin'], ['title', 'Soin'], ['event_type_label', 'Type'], ['event_date', 'Date'], ['status_label', 'Statut'], ['cost', 'Coût']] },
  finance: { title: 'Finances', singular: 'opération', path: '/finance/transactions/', fields: [['category', 'Catégorie (ID)', 'number'], ['transaction_type', 'Type', 'select', [['income', 'Recette'], ['expense', 'Dépense']]], ['amount', 'Montant (FCFA)', 'number'], ['transaction_date', 'Date', 'date'], ['description', 'Description', 'text'], ['payment_method', 'Paiement', 'select', [['cash', 'Espèces'], ['mobile_money', 'Mobile Money'], ['bank', 'Virement bancaire'], ['other', 'Autre']]], ['rabbit', 'Lapin (ID, optionnel)', 'number'], ['reference', 'Référence', 'text'], ['notes', 'Notes', 'textarea']], columns: [['transaction_date', 'Date'], ['description', 'Description'], ['category_name', 'Catégorie'], ['transaction_type_label', 'Type'], ['amount', 'Montant'], ['payment_method_label', 'Paiement']] },
  categories: { title: 'Catégories financières', singular: 'catégorie', path: '/finance/categories/', fields: [['name', 'Nom', 'text'], ['transaction_type', 'Type', 'select', [['income', 'Recette'], ['expense', 'Dépense']]], ['description', 'Description', 'textarea'], ['is_active', 'Active', 'checkbox']], columns: [['id', 'ID'], ['name', 'Nom'], ['transaction_type_label', 'Type'], ['description', 'Description'], ['is_active', 'Active']] },
  matings: { title: 'Accouplements', singular: 'accouplement', path: '/breeding/matings/', fields: [['female', 'Femelle (ID)', 'number'], ['male', 'Mâle (ID)', 'number'], ['mating_date', 'Date', 'date'], ['status', 'Statut', 'select', [['planned', 'Planifié'], ['completed', 'Effectué'], ['failed', 'Sans résultat'], ['cancelled', 'Annulé']]], ['observations', 'Observations', 'textarea']], columns: [['female_code', 'Femelle'], ['male_code', 'Mâle'], ['mating_date', 'Date'], ['status', 'Statut'], ['observations', 'Observations']] },
  pregnancies: { title: 'Gestations', singular: 'gestation', path: '/breeding/pregnancies/', fields: [['mating', 'Accouplement (ID)', 'number'], ['confirmation_date', 'Date de confirmation', 'date'], ['gestation_duration', 'Durée (jours)', 'number'], ['status', 'Statut', 'select', [['ongoing', 'En cours'], ['confirmed', 'Confirmée'], ['completed', 'Terminée'], ['failed', 'Échec'], ['unknown', 'Incertaine']]], ['observations', 'Observations', 'textarea']], columns: [['female_code', 'Femelle'], ['male_code', 'Mâle'], ['expected_birth_date', 'Mise bas prévue'], ['actual_birth_date', 'Mise bas réelle'], ['status', 'Statut']] },
  litters: { title: 'Portées', singular: 'portée', path: '/breeding/litters/', fields: [['pregnancy', 'Gestation (ID)', 'number'], ['birth_date', 'Date de naissance', 'date'], ['total_born', 'Nés au total', 'number'], ['alive_count', 'Vivants', 'number'], ['stillborn_count', 'Mort-nés', 'number'], ['observations', 'Observations', 'textarea']], columns: [['mother_code', 'Mère'], ['father_code', 'Père'], ['birth_date', 'Naissance'], ['total_born', 'Total'], ['alive_count', 'Vivants'], ['kits_created', 'Lapereaux créés']] },
  weanings: { title: 'Sevrages', singular: 'sevrage', path: '/breeding/weanings/', fields: [['litter', 'Portée (ID)', 'number'], ['weaning_date', 'Date de sevrage', 'date'], ['weaned_count', 'Nombre sevré', 'number'], ['observations', 'Observations', 'textarea']], columns: [['litter', 'Portée'], ['weaning_date', 'Date'], ['weaned_count', 'Nombre sevré'], ['observations', 'Observations']] },
}

function errorText(error) {
  const data = error?.response?.data
  if (!data) return 'Impossible de joindre le serveur. Vérifiez la connexion et l’adresse de l’API.'
  if (typeof data.detail === 'string') return data.detail
  if (typeof data === 'string') return data
  return Object.entries(data).map(([key, value]) => `${key}: ${Array.isArray(value) ? value.join(' ') : typeof value === 'object' ? JSON.stringify(value) : value}`).join(' · ')
}
function useAuth() {
  const [token, setToken] = useState(tokenStore.get())
  const [toast, setToast] = useState('')
  const notify = useCallback((message) => { setToast(message); window.setTimeout(() => setToast(''), 3200) }, [])
  const signOut = useCallback(async () => { try { if (tokenStore.get()) await api.logout() } catch { /* clear local session even if the server is unreachable */ } finally { tokenStore.clear(); setToken(null) } }, [])
  return { token, setToken: (value) => { tokenStore.set(value); setToken(value) }, signOut, toast, notify }
}

function Login({ onLogin }) {
  const [pin, setPin] = useState('')
  const [confirm, setConfirm] = useState('')
  const [initializing, setInitializing] = useState(false)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const navigate = useNavigate()
  const submit = async (event) => {
    event.preventDefault(); setError('')
    if (!/^\d{6}$/.test(pin)) return setError('Le PIN doit contenir exactement six chiffres.')
    if (initializing && pin !== confirm) return setError('Les deux PIN ne correspondent pas.')
    setBusy(true)
    try { const { data } = initializing ? await api.setup(pin, confirm) : await api.login(pin); onLogin(data.token); navigate('/') }
    catch (e) { setError(errorText(e)) } finally { setBusy(false) }
  }
  return <main className="login-page"><div className="login-art"><div className="brand-mark large"><Rabbit size={29}/></div><span className="eyebrow">PILOTAGE D’ÉLEVAGE</span><h1>Votre élevage,<br/>en bonne santé.</h1><p>Les informations utiles, au bon endroit, pour suivre votre cheptel chaque jour.</p><div className="login-art-foot"><span className="pulse-dot"/> Espace personnel sécurisé</div></div><section className="login-panel"><div className="login-box"><div className="brand-inline"><span className="brand-mark"><Rabbit size={21}/></span><strong>Lapins<span>Gestion</span></strong></div><span className="eyebrow">ESPACE PERSONNEL</span><h2>{initializing ? 'Créer votre accès' : 'Bon retour'}</h2><p className="muted">{initializing ? 'Choisissez un code PIN personnel à six chiffres.' : 'Saisissez votre code PIN pour continuer.'}</p><form onSubmit={submit} className="login-form"><label>Code PIN<input autoFocus inputMode="numeric" autoComplete="one-time-code" type="password" value={pin} onChange={e=>setPin(e.target.value.replace(/\D/g,'').slice(0,6))} placeholder="••••••" maxLength={6}/></label>{initializing && <label>Confirmer le code PIN<input inputMode="numeric" autoComplete="one-time-code" type="password" value={confirm} onChange={e=>setConfirm(e.target.value.replace(/\D/g,'').slice(0,6))} placeholder="••••••" maxLength={6}/></label>}{error&&<div className="alert error">{error}</div>}<button className="button primary full" disabled={busy}>{busy?'Veuillez patienter…':initializing?'Initialiser mon accès':'Se connecter'}</button></form><button className="link-button" onClick={()=>{setInitializing(!initializing);setError('')}}>{initializing?'J’ai déjà un accès':'Première utilisation ? Initialiser le compte'}</button><p className="security-note"><ShieldCheck size={15}/> Votre PIN n’est jamais enregistré dans le navigateur.</p></div></section></main>
}

function Shell({ children, onSignOut, notify }) {
  const [mobileOpen, setMobileOpen] = useState(false)
  const [online, setOnline] = useState(navigator.onLine)
  useEffect(() => { const update = () => setOnline(navigator.onLine); window.addEventListener('online', update); window.addEventListener('offline', update); return () => { window.removeEventListener('online', update); window.removeEventListener('offline', update) } }, [])
  const location = useLocation()
  const title = modules.find(x=>x.to===location.pathname)?.label || configs[location.pathname.split('/')[1]]?.title || 'Paramètres'
  return <div className="app-shell"><aside className={`sidebar ${mobileOpen?'open':''}`}><div className="brand-inline sidebar-brand"><span className="brand-mark"><Rabbit size={21}/></span><strong>Lapins<span>Gestion</span></strong><button className="icon-button close-menu" onClick={()=>setMobileOpen(false)} aria-label="Fermer le menu"><X/></button></div><div className="side-label">ESPACE D’ÉLEVAGE</div><nav>{modules.map(({label,to,icon:Icon})=><NavLink key={to} end={to==='/'} to={to} onClick={()=>setMobileOpen(false)} className={({isActive})=>`nav-item ${isActive?'active':''}`}><Icon size={18}/><span>{label}</span></NavLink>)}</nav><div className="sidebar-bottom"><div className="help-box"><div className="help-icon"><CircleHelp size={17}/></div><strong>Gardez le cap</strong><p>Actualisez vos données pour suivre votre élevage.</p><button onClick={()=>notify('Les données affichées proviennent de l’API.')} className="help-link">En savoir plus <span>→</span></button></div><button className="nav-item" onClick={onSignOut}><LogOut size={18}/><span>Déconnexion</span></button><div className="profile"><div className="avatar">A</div><div><strong>Administrateur</strong><small>Compte personnel</small></div><ShieldCheck className="profile-shield" size={17}/></div></div></aside>{mobileOpen&&<button className="scrim" aria-label="Fermer le menu" onClick={()=>setMobileOpen(false)}/>}<div className="main-wrap"><header className="topbar"><button className="icon-button mobile-menu" onClick={()=>setMobileOpen(true)} aria-label="Ouvrir le menu"><Menu/></button><div className="crumb"><span>ÉLEVAGE</span><b>/</b><strong>{title}</strong></div><div className="top-actions"><span className={`connection ${online?'':'offline'}`}><i/> {online?'Connecté':'Hors ligne'}</span><button className="icon-button" title="Actualiser la page" onClick={()=>window.dispatchEvent(new Event('lapins-refresh'))}><RefreshCw size={17}/></button><NavLink to="/settings" className="icon-button" aria-label="Paramètres"><Settings size={18}/></NavLink><div className="avatar small">A</div></div></header><main className="content">{children}</main><footer className="footer">LapinsGestion <span>·</span> Votre élevage, suivi avec soin</footer></div></div>
}

function PageHeading({ eyebrow, title, subtitle, action }) { return <div className="page-heading"><div><span className="eyebrow">{eyebrow}</span><h1>{title}</h1><p>{subtitle}</p></div>{action}</div> }
function Metric({ label, value, hint, icon: Icon, tone='green' }) { return <article className="metric-card"><div className={`metric-icon ${tone}`}><Icon size={19}/></div><div className="metric-label">{label}</div><strong className="metric-value">{value ?? '—'}</strong><div className="metric-hint">{hint}</div></article> }
function RecentActivity({items=[]}) { return <section className="panel activity-panel"><div className="panel-heading"><div><h3>Activité récente</h3><p>Événements de l’élevage</p></div><Activity size={17} color="#6f8d73"/></div>{items.length?<div className="activity-list">{items.slice(0,8).map((item,index)=><div className="activity-row" key={`${item.kind}-${item.occurred_at}-${index}`}><span className={`activity-icon ${item.kind}`}>{item.kind==='health'?<HeartPulse size={14}/>:item.kind==='finance'?<Coins size={14}/>:item.kind==='feeding'?<Apple size={14}/>:item.kind==='cage'?<Warehouse size={14}/>:<Rabbit size={14}/>}</span><span className="activity-copy"><b>{item.label}</b><small>{item.detail}</small></span><time>{new Date(item.occurred_at).toLocaleDateString('fr-FR',{day:'numeric',month:'short'})}</time></div>)}</div>:<div className="small-empty">Aucune activité enregistrée.</div>}</section> }
function Dashboard() {
  const [data,setData]=useState(null),[history,setHistory]=useState(null),[loading,setLoading]=useState(true),[error,setError]=useState('')
  const loadDashboard=useCallback(()=>Promise.all([api.dashboard(),api.dashboardHistory()]),[])
  const applyDashboard=useCallback(([overview,events])=>{setData(overview.data);setHistory(events.data);setError('');setLoading(false)},[])
  const handleDashboardError=useCallback(e=>{setError(errorText(e));setLoading(false)},[])
  const refresh=useCallback(()=>{loadDashboard().then(applyDashboard).catch(handleDashboardError)},[loadDashboard,applyDashboard,handleDashboardError])
  const refreshWithIndicator=useCallback(()=>{setLoading(true);refresh()},[refresh])
  useEffect(()=>{loadDashboard().then(applyDashboard).catch(handleDashboardError);window.addEventListener('lapins-refresh',refreshWithIndicator);return()=>window.removeEventListener('lapins-refresh',refreshWithIndicator)},[loadDashboard,applyDashboard,handleDashboardError,refreshWithIndicator])
  const d=data||{}, l=d.livestock||{}, c=d.cages||{}, f=d.feeding||{}, h=d.health||{}, money=d.finance||{}, b=d.breeding||{}
  if(loading&&!data)return <div className="loading-state"><span className="spinner"/>Chargement du tableau de bord…</div>
  return <><PageHeading eyebrow="VUE QUOTIDIENNE" title="Bonjour, administrateur" subtitle="Voici la situation actuelle de votre élevage." action={<button className="button secondary" onClick={refreshWithIndicator}><RefreshCw size={16}/> Actualiser</button>}/>{error&&<div className="alert error">{error}</div>}<div className="section-title"><div><h2>Vue d’ensemble</h2><span>Données de l’API · {data?.generated_at?new Date(data.generated_at).toLocaleString('fr-FR'):''}</span></div><span className="live-badge"><i/> À JOUR</span></div><div className="metrics-grid"><Metric label="Lapins enregistrés" value={l.total} hint={`${l.active??0} actifs`} icon={Rabbit}/><Metric label="Femelles" value={l.female} hint="Dans le cheptel" icon={Rabbit} tone="rose"/><Metric label="Mâles" value={l.male} hint="Dans le cheptel" icon={Rabbit} tone="gold"/><Metric label="Compartiments occupés" value={`${c.occupied_compartments??'—'} / ${c.total_compartments??'—'}`} hint={`${c.occupancy_rate??0}% d’occupation`} icon={Warehouse} tone="blue"/></div><div className="dashboard-grid"><div className="dashboard-main"><HistoryChart title="Lapins enregistrés" rows={history?.months} series={['rabbit_registrations']} colors={['#467b53']}/><div className="lower-grid"><section className="panel mini-panel"><div className="panel-heading"><div><h3>Reproduction</h3><p>Activité du mois</p></div><div className="panel-icon lavender"><CalendarDays size={17}/></div></div><div className="mini-stats"><div><strong>{b.births_this_month??'—'}</strong><span>Lapereaux nés</span></div><div><strong>{b.litters_this_month??'—'}</strong><span>Portées</span></div></div><div className="mini-foot"><span>Gestations à venir</span><b>{b.upcoming_births??'—'}</b></div></section><section className="panel mini-panel"><div className="panel-heading"><div><h3>Finances</h3><p>Ce mois-ci</p></div><div className="panel-icon mint"><Coins size={17}/></div></div><div className="finance-highlight"><strong>{money.monthly_balance??'—'} <small>FCFA</small></strong><span>Solde mensuel</span></div><div className="finance-lines"><span><ArrowUpRight size={15}/> Recettes <b>{money.monthly_income??'—'}</b></span><span><ArrowDownRight size={15}/> Dépenses <b>{money.monthly_expenses??'—'}</b></span></div></section></div><HistoryChart title="Recettes et dépenses" rows={history?.months} series={['income','expenses']} colors={['#467b53','#c77c66']}/><HistoryChart title="Naissances enregistrées" rows={history?.months} series={['births']} colors={['#8b73a8']}/><HistoryChart title="Consommation alimentaire" rows={history?.months} series={['feed_consumption_kg']} colors={['#d99135']}/></div><aside className="dashboard-side"><RecentActivity items={history?.recent_activity}/><SexDistribution male={l.male} female={l.female} unknown={l.unknown_sex}/><section className="panel occupancy-panel"><div className="panel-heading"><div><h3>Capacité des cages</h3><p>Occupation des compartiments</p></div><div className="panel-icon blue"><Building2 size={17}/></div></div><div className="occupancy-number">{c.occupancy_rate??0}<small>%</small></div><div className="progress-track"><div style={{width:`${Math.min(c.occupancy_rate||0,100)}%`}}/></div><div className="occupancy-meta"><span>{c.occupied_places??0} places occupées</span><b>{c.total_capacity??0} capacité</b></div><div className="occupancy-meta"><span>Places disponibles</span><b>{c.available_places??0}</b></div></section><section className="panel stock-panel"><div className="panel-heading"><div><h3>Stock alimentaire</h3><p>{f.feed_types?.length??0} types d’aliments</p></div><div className="panel-icon orange"><Apple size={17}/></div></div><div className="stock-total"><strong>{f.total_stock_kg??'—'}</strong><span>kg en stock</span></div>{f.feed_types?.length?f.feed_types.slice(0,4).map(x=><div className="stock-row" key={x.id}><span><i className={x.is_low_stock?'warn':''}/>{x.name}</span><b>{x.current_stock} kg</b></div>):<div className="small-empty">Aucun stock enregistré.</div>}<div className="stock-warning"><Bell size={15}/><span>{f.low_stock_count??0} alerte{f.low_stock_count===1?'':'s'} de stock faible</span></div></section><NavLink to="/health" className="health-note"><div className="health-note-icon"><HeartPulse size={18}/></div><div><strong>Suivi sanitaire</strong><p>{h.upcoming_records??0} soin(s) à venir · {h.overdue_records??0} en retard</p></div><span className="health-chevron">›</span></NavLink></aside></div></>
}

function fieldValue(item, field) { const value=item[field]; if(value===null||value===undefined||value==='')return '—'; if(typeof value==='boolean')return value?'Oui':'Non'; return String(value) }
const relations = {
  rabbits: { father: { path: '/rabbits/', params: { sex: 'male' }, label: row => `${row.rabbit_code}${row.name ? ` · ${row.name}` : ''}`, optional: true }, mother: { path: '/rabbits/', params: { sex: 'female' }, label: row => `${row.rabbit_code}${row.name ? ` · ${row.name}` : ''}`, optional: true } },
  cages: { building: { path: '/cages/buildings/', label: row => `${row.code} · ${row.name}` } },
  compartments: { cage: { path: '/cages/cages/', label: row => `${row.code} · ${row.name}` } },
  assignments: { rabbit: { path: '/rabbits/', label: row => `${row.rabbit_code}${row.name ? ` · ${row.name}` : ''}` }, compartment: { path: '/cages/compartments/', label: row => `${row.code} · ${row.cage_name}` } },
  cleanings: { cage: { path: '/cages/cages/', label: row => `${row.code} · ${row.name}` }, compartment: { path: '/cages/compartments/', label: row => `${row.code} · ${row.cage_name}` } },
  health: { rabbit: { path: '/rabbits/', label: row => `${row.rabbit_code}${row.name ? ` · ${row.name}` : ''}` } },
  finance: { category: { path: '/finance/categories/', label: row => `${row.name} · ${row.transaction_type_label}` }, rabbit: { path: '/rabbits/', label: row => `${row.rabbit_code}${row.name ? ` · ${row.name}` : ''}`, optional: true } },
  matings: {
    female: { path: '/rabbits/', params: { sex: 'female', status: 'active' }, label: row => `${row.rabbit_code}${row.name ? ` · ${row.name}` : ''}` },
    male: { path: '/rabbits/', params: { sex: 'male', status: 'active' }, label: row => `${row.rabbit_code}${row.name ? ` · ${row.name}` : ''}` },
  },
  pregnancies: { mating: { path: '/breeding/matings/', label: row => `#${row.id} · ${row.female_code} × ${row.male_code}` } },
  litters: { pregnancy: { path: '/breeding/pregnancies/', label: row => `#${row.id} · ${row.female_code}` } },
  weanings: { litter: { path: '/breeding/litters/', label: row => `#${row.id} · ${row.birth_date}` } },
  transfer: {
    assignment: { path: '/cages/assignments/', params: { current: 'true' }, label: row => `#${row.id} · ${row.rabbit_code} · ${row.cage_code}` },
    destination_id: { path: '/cages/compartments/', label: row => `${row.code} · ${row.cage_name} · ${row.available_places} place(s)`, filter: items => items.filter(row => row.available_places > 0 && row.effective_status === 'available') },
  },
}

function RelationSelect({ configKey, name, label, value, required }) {
  const [options, setOptions] = useState([])
  const [loading, setLoading] = useState(true)
  const relation = relations[configKey]?.[name]
  useEffect(() => {
    let active = true
    const load = async () => {
      if (!relation) { setLoading(false); return }
      try {
        let response = await api.list(relation.path, { ...relation.params, page: 1 })
        let items = []
        for (let pages = 0; pages < 50; pages += 1) {
          const data = response.data
          items = items.concat(Array.isArray(data) ? data : data.results || [])
          if (Array.isArray(data) || !data.next) break
          response = await http.get(data.next)
        }
        if (active) setOptions(relation.filter ? relation.filter(items) : items)
      } catch {
        if (active) setOptions([])
      } finally {
        if (active) setLoading(false)
      }
    }
    load()
    return () => { active = false }
  }, [configKey, name, relation])
  return <label>{label}<select name={name} defaultValue={value ?? ''} required={required}><option value="">{loading ? 'Chargement…' : 'Choisir…'}</option>{options.map(item => <option key={item.id} value={item.id}>{relation.label(item)}</option>)}</select></label>
}

function ResourcePage({ configKey, showHeading = true }) {
  const config = configs[configKey]
  const [rows, setRows] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [query, setQuery] = useState('')
  const [page, setPage] = useState(1)
  const [meta, setMeta] = useState({ count: 0, next: null, previous: null })
  const [modal, setModal] = useState(false)
  const [editing, setEditing] = useState(null)
  const [saving, setSaving] = useState(false)
  const [formError, setFormError] = useState('')
  const [toast, setToast] = useState('')

  const loadRows = useCallback(() => api.list(config.path, { page }).then(response => response.data), [config.path, page])
  const applyRows = useCallback(data => {
    const items = Array.isArray(data) ? data : data.results || []
    setRows(items)
    setMeta({ count: Array.isArray(data) ? items.length : data.count || 0, next: data.next || null, previous: data.previous || null })
    setError('')
    setLoading(false)
  }, [])
  const handleRowsError = useCallback(error => {
    setError(errorText(error))
    setLoading(false)
  }, [])
  const fetchRows = useCallback((showLoading = false) => {
    if (showLoading) setLoading(true)
    loadRows().then(applyRows).catch(handleRowsError)
  }, [loadRows, applyRows, handleRowsError])
  const refreshRows = useCallback(() => fetchRows(true), [fetchRows])

  useEffect(() => {
    loadRows().then(applyRows).catch(handleRowsError)
    window.addEventListener('lapins-refresh', refreshRows)
    return () => window.removeEventListener('lapins-refresh', refreshRows)
  }, [loadRows, applyRows, handleRowsError, refreshRows])

  const filtered = useMemo(() => rows.filter(row => JSON.stringify(row).toLowerCase().includes(query.toLowerCase())), [rows, query])
  const save = async event => {
    event.preventDefault()
    setSaving(true)
    setFormError('')
    const form = new FormData(event.currentTarget)
    const body = {}
    config.fields.forEach(([key, , type]) => {
      if (type === 'readonly') return
      if (type === 'checkbox') { body[key] = form.get(key) === 'on'; return }
      const value = form.get(key)
      if (value !== '' && value !== null) body[key] = type === 'number' || relations[configKey]?.[key] ? Number(value) : value
    })
    try {
      if (editing) await api.update(config.path, editing.id, body)
      else await api.create(config.path, body)
      setModal(false)
      setEditing(null)
      setToast(`${config.singular[0].toUpperCase() + config.singular.slice(1)} enregistré.`)
      fetchRows()
      window.setTimeout(() => setToast(''), 3000)
    } catch (err) {
      setFormError(errorText(err))
    } finally {
      setSaving(false)
    }
  }

  const startEdit = row => {
    if (configKey === 'assignments') return
    setEditing(row)
    setModal(true)
    setFormError('')
  }
  const requiredFields = ['name', 'title', 'mating_date', 'birth_date', 'weaning_date', 'total_born', 'alive_count', 'stillborn_count', 'weaned_count', 'event_type', 'event_date', 'amount', 'transaction_date', 'transaction_type', 'cleaning_type', 'status', 'capacity', 'minimum_stock', 'female', 'male', 'mating', 'pregnancy', 'litter', 'building', 'cage', 'rabbit', 'compartment', 'category']

  return <>
    {showHeading && <PageHeading eyebrow="GESTION DE L’ÉLEVAGE" title={config.title} subtitle={`Consultez et gérez ${config.title.toLowerCase()} à partir des données enregistrées.`} action={<div className="heading-actions">
      {['buildings', 'cages', 'compartments', 'assignments', 'cleanings'].includes(configKey) && <div className="subnav">{[['Bâtiments', '/cages/buildings'], ['Cages', '/cages/cages'], ['Compartiments', '/cages/compartments'], ['Affectations', '/cages/assignments'], ['Nettoyages', '/cages/cleanings']].map(([label, to]) => <NavLink key={to} to={to}>{label}</NavLink>)}</div>}
      {configKey === 'categories' && <NavLink className="button secondary" to="/finance">Transactions</NavLink>}
      <button className="button primary" onClick={() => { setEditing(null); setModal(true); setFormError('') }}><Plus size={17}/> Ajouter {config.singular}</button>
    </div>} />}
    {error && <div className="alert error">{error}<button onClick={fetchRows} className="alert-action">Réessayer</button></div>}
    <section className="panel table-panel">
      <div className="table-toolbar"><div><h3>Enregistrements</h3><p>{meta.count} résultat{meta.count === 1 ? '' : 's'} · page {page}</p></div><label className="search-box"><Search size={16}/><input value={query} onChange={e => setQuery(e.target.value)} placeholder="Rechercher sur cette page…"/></label></div>
      {loading ? <div className="loading-state compact"><span className="spinner"/>Chargement…</div> : !filtered.length ? <div className="empty-state"><div className="empty-icon"><Rabbit size={21}/></div><strong>{rows.length ? 'Aucun résultat trouvé' : 'Aucune donnée enregistrée'}</strong><span>{rows.length ? 'Essayez avec un autre terme.' : 'Ajoutez un premier enregistrement pour commencer le suivi.'}</span>{!rows.length && <button className="button secondary" onClick={() => { setEditing(null); setModal(true) }}><Plus size={15}/> Ajouter {config.singular}</button>}</div> : <div className="table-scroll"><table><thead><tr>{config.columns.map(([key, label]) => <th key={key}>{label}</th>)}<th className="actions-col">Actions</th></tr></thead><tbody>{filtered.map(row => <tr key={row.id}>{config.columns.map(([key, label]) => <td key={key} data-label={label}>{['is_low_stock', 'is_active', 'is_current', 'kits_created'].includes(key) ? <span className={`status-pill ${row[key] ? 'positive' : 'neutral'}`}><span/>{row[key] ? 'Oui' : 'Non'}</span> : fieldValue(row, key)}</td>)}<td data-label="Actions">{configKey === 'rabbits' && <NavLink className="row-action" to={`/rabbits/${row.id}`}>Fiche</NavLink>}{configKey !== 'assignments' && <button className="row-action" onClick={() => startEdit(row)}>Modifier</button>}{configKey !== 'assignments' && <button className="row-action danger-text" onClick={async () => { if (!window.confirm('Confirmer la suppression ou l’archivage ?')) return; try { await api.remove(config.path, row.id); setToast('Opération confirmée par le serveur.'); fetchRows() } catch (e) { setError(errorText(e)) } }}>Supprimer</button>}</td></tr>)}</tbody></table></div>}
      <div className="pager"><button className="button secondary" disabled={!meta.previous || loading} onClick={() => setPage(value => Math.max(1, value - 1))}>Précédent</button><span>Page {page}</span><button className="button secondary" disabled={!meta.next || loading} onClick={() => setPage(value => value + 1)}>Suivant</button></div>
    </section>
    {toast && <div className="toast"><Check size={16}/>{toast}</div>}
    {modal && <div className="modal-backdrop" onMouseDown={event => { if (event.target === event.currentTarget) { setModal(false); setEditing(null) } }}><section className="modal"><div className="modal-head"><div><span className="eyebrow">ENREGISTREMENT</span><h2>{editing ? 'Modifier' : 'Ajouter'} {config.singular}</h2></div><button className="icon-button" onClick={() => { setModal(false); setEditing(null) }} aria-label="Fermer"><X/></button></div><form onSubmit={save}><div className="form-grid">{config.fields.map(([key, label, type, options]) => {
      const relation = relations[configKey]?.[key]
      if (relation) return <RelationSelect key={key} configKey={configKey} name={key} label={label} value={editing?.[key]} required={!relation.optional && requiredFields.includes(key)} />
      if (type === 'checkbox') return <label key={key} className="checkbox-field"><input name={key} type="checkbox" defaultChecked={editing?.[key] ?? (key === 'is_active')}/>{label}</label>
      if (type === 'select') return <label key={key}>{label}<select name={key} defaultValue={editing?.[key] || options?.[0]?.[0]} required={requiredFields.includes(key)}><option value="">Choisir…</option>{options.map(([value, text]) => <option key={value} value={value}>{text}</option>)}</select></label>
      if (type === 'textarea') return <label key={key} className="span-two">{label}<textarea name={key} rows="3" defaultValue={editing?.[key] || ''}/></label>
      return <label key={key}>{label}<input name={key} type={type === 'readonly' ? 'text' : type} defaultValue={editing?.[key] ?? ''} readOnly={type === 'readonly'} required={requiredFields.includes(key)} step={type === 'number' ? 'any' : undefined}/></label>
    })}</div>{formError && <div className="alert error">{formError}</div>}<div className="modal-actions"><button type="button" className="button secondary" onClick={() => { setModal(false); setEditing(null) }}>Annuler</button><button className="button primary" disabled={saving}>{saving ? 'Enregistrement…' : 'Enregistrer'}</button></div></form></section></div>}
  </>
}


function FinancePage(){const [summary,setSummary]=useState(null),[error,setError]=useState('');useEffect(()=>{api.list('/finance/summary/').then(r=>setSummary(r.data)).catch(e=>setError(errorText(e)))},[]);return <><PageHeading eyebrow="PILOTAGE FINANCIER" title="Finances" subtitle="Suivez les recettes, dépenses et catégories de votre élevage." action={<div className="heading-actions"><NavLink to="/finance/categories" className="button secondary">Catégories</NavLink><NavLink to="/finance/transactions" className="button primary"><Plus size={15}/> Nouvelle opération</NavLink></div>}/>{error&&<div className="alert error">{error}</div>}<div className="metrics-grid finance-metrics"><Metric label="Recettes totales" value={summary?.total_income??'—'} hint="FCFA · période complète" icon={ArrowUpRight}/><Metric label="Dépenses totales" value={summary?.total_expenses??'—'} hint="FCFA · période complète" icon={ArrowDownRight} tone="rose"/><Metric label="Solde" value={summary?.balance??'—'} hint="FCFA" icon={Coins} tone="blue"/><Metric label="Bénéfice net" value={summary?.net_profit??'—'} hint="FCFA" icon={Activity}/></div><div className="finance-links"><div className="panel feature-card"><div className="panel-icon mint"><Coins size={18}/></div><h3>Opérations financières</h3><p>Consultez, ajoutez et modifiez les recettes et dépenses enregistrées.</p><NavLink className="button secondary" to="/finance/transactions">Ouvrir les transactions</NavLink></div><div className="panel feature-card"><div className="panel-icon blue"><Building2 size={18}/></div><h3>Catégories</h3><p>Organisez les opérations par type de recette ou de dépense.</p><NavLink className="button secondary" to="/finance/categories">Gérer les catégories</NavLink></div></div></>}

function CagesPage() {
  const [data, setData] = useState(null)
  const [error, setError] = useState('')
  const loadCageStats = useCallback(() => api.dashboard().then(response => response.data.cages), [])
  const applyCageStats = useCallback(cages => {
    setData(cages)
    setError('')
  }, [])
  const handleCageStatsError = useCallback(err => setError(errorText(err)), [])
  const refresh = useCallback(() => {
    loadCageStats().then(applyCageStats).catch(handleCageStatsError)
  }, [loadCageStats, applyCageStats, handleCageStatsError])

  useEffect(() => {
    loadCageStats().then(applyCageStats).catch(handleCageStatsError)
    window.addEventListener('lapins-refresh', refresh)
    return () => window.removeEventListener('lapins-refresh', refresh)
  }, [loadCageStats, applyCageStats, handleCageStatsError, refresh])

  const cages = data || {}
  const sections = [
    { title: 'Bâtiments', description: 'Organisez les espaces de votre élevage.', to: '/cages/buildings', icon: Building2 },
    { title: 'Cages', description: 'Consultez les cages et leur état de service.', to: '/cages/cages', icon: Warehouse },
    { title: 'Compartiments', description: 'Suivez les capacités et les places disponibles.', to: '/cages/compartments', icon: Rabbit },
    { title: 'Affectations', description: 'Visualisez les lapins installés dans chaque espace.', to: '/cages/assignments', icon: Activity },
    { title: 'Nettoyages', description: 'Consignez les opérations d’entretien et de désinfection.', to: '/cages/cleanings', icon: Check },
  ]

  return <div className="cages-page">
    <PageHeading eyebrow="ESPACES DE VIE" title="Cages et bâtiments" subtitle="Retrouvez les espaces de votre élevage, leur occupation et leur entretien." action={<button className="button secondary" onClick={refresh}><RefreshCw size={16}/> Actualiser</button>}/>
    {error && <div className="alert error">{error}</div>}
    <div className="metrics-grid">
      <Metric label="Compartiments" value={cages.total_compartments ?? '—'} hint="Espaces aménagés" icon={Warehouse} tone="blue"/>
      <Metric label="Capacité totale" value={cages.total_capacity ?? '—'} hint="Nombre de places aménagées" icon={Building2}/>
      <Metric label="Places occupées" value={cages.occupied_places ?? '—'} hint={`${cages.occupancy_rate ?? 0}% de la capacité`} icon={Rabbit} tone="rose"/>
      <Metric label="Places libres" value={cages.available_places ?? '—'} hint={`${cages.occupied_compartments ?? 0} compartiment(s) occupé(s)`} icon={Activity} tone="gold"/>
    </div>
    <div className="cage-sections" aria-label="Gestion des espaces">
      {sections.map(({ title, description, to, icon: Icon }) => <NavLink className="panel cage-section" to={to} key={to}>
        <span className="panel-icon mint"><Icon size={18}/></span>
        <span className="cage-section-copy"><strong>{title}</strong><small>{description}</small></span>
        <span className="cage-section-arrow" aria-hidden="true">→</span>
      </NavLink>)}
    </div>
  </div>
}

function RabbitDetail() {
  const { id } = useParams()
  const [rabbit, setRabbit] = useState(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const [photoBusy, setPhotoBusy] = useState(false)
  const [toast, setToast] = useState('')
  const weightUnit = localStorage.getItem('lapins_weight_unit') || 'g'
  const load = useCallback(() => http.get(`/rabbits/${id}/`).then(response => setRabbit(response.data)).catch(err => setError(errorText(err))), [id])
  useEffect(() => { load() }, [load])

  const addWeight = async event => {
    event.preventDefault()
    const form = event.currentTarget
    const fields = new FormData(form)
    setBusy(true)
    setError('')
    try {
      const grams = weightUnit === 'kg' ? Math.round(Number(fields.get('weight')) * 1000) : Number(fields.get('weight'))
      await http.post(`/rabbits/${id}/weights/`, { weight_grams: grams, measured_at: new Date().toISOString(), notes: fields.get('notes') || '' })
      setToast('Pesée enregistrée.')
      form.reset()
      await load()
      window.setTimeout(() => setToast(''), 3000)
    } catch (err) {
      setError(errorText(err))
    } finally {
      setBusy(false)
    }
  }

  const addPhoto = async event => {
    event.preventDefault()
    const form = event.currentTarget
    const fields = new FormData(form)
    setPhotoBusy(true)
    setError('')
    try {
      const payload = new FormData()
      payload.append('image', fields.get('image'))
      payload.append('caption', fields.get('caption') || '')
      payload.append('is_primary', fields.get('is_primary') === 'on' ? 'true' : 'false')
      await http.post(`/rabbits/${id}/photos/`, payload, { headers: { 'Content-Type': 'multipart/form-data' } })
      setToast('Photo enregistrée.')
      form.reset()
      await load()
      window.setTimeout(() => setToast(''), 3000)
    } catch (err) {
      setError(errorText(err))
    } finally {
      setPhotoBusy(false)
    }
  }

  const displayWeight = grams => weightUnit === 'kg' ? `${(Number(grams) / 1000).toFixed(2)} kg` : `${grams} g`
  if (!rabbit && !error) return <div className="loading-state"><span className="spinner"/>Chargement de la fiche…</div>
  return <>
    <PageHeading eyebrow="FICHE INDIVIDUELLE" title={rabbit?.rabbit_code || 'Fiche lapin'} subtitle={rabbit?.name || 'Informations, pesées et historique du lapin.'} action={<NavLink to="/rabbits" className="button secondary">Retour au cheptel</NavLink>}/>
    {error && <div className="alert error">{error}</div>}
    {rabbit && <>
      <div className="detail-grid">
        <section className="panel detail-card">
          <div className="detail-rabbit"><div className="detail-avatar"><Rabbit size={26}/></div><div><span className="eyebrow">{rabbit.rabbit_code}</span><h2>{rabbit.name || 'Sans nom'}</h2><span className="status-pill positive"><span/>{rabbit.status}</span></div></div>
          <dl className="detail-list">{[['Sexe', rabbit.sex], ['Race', rabbit.breed], ['Couleur', rabbit.color], ['Naissance', rabbit.birth_date], ['Origine', rabbit.origin], ['Poids récent', rabbit.latest_weight_grams ? displayWeight(rabbit.latest_weight_grams) : '—'], ['Père', rabbit.father ?? '—'], ['Mère', rabbit.mother ?? '—']].map(([label, value]) => <div key={label}><dt>{label}</dt><dd>{value || '—'}</dd></div>)}</dl>
          {rabbit.note && <div className="detail-note"><b>Notes</b><p>{rabbit.note}</p></div>}
        </section>
        <div className="detail-column">
          <section className="panel settings-card"><div className="settings-intro"><div className="panel-icon mint"><Activity size={18}/></div><div><h3>Nouvelle pesée</h3><p>Unité choisie : {weightUnit}.</p></div></div><form className="settings-form" onSubmit={addWeight}><label>Poids ({weightUnit})<input type="number" name="weight" min="0.001" step={weightUnit === 'kg' ? '0.001' : '1'} required/></label><label>Notes<textarea name="notes" rows="2"/></label><button className="button primary" disabled={busy}>{busy ? 'Enregistrement…' : 'Ajouter la pesée'}</button></form></section>
          <section className="panel settings-card"><div className="settings-intro"><div className="panel-icon lavender"><Plus size={18}/></div><div><h3>Ajouter une photo</h3><p>JPG, PNG ou WebP · 5 Mo maximum.</p></div></div><form className="settings-form" onSubmit={addPhoto}><label>Fichier image<input type="file" name="image" accept=".jpg,.jpeg,.png,.webp" required/></label><label>Légende<input name="caption"/></label><label className="checkbox-field"><input type="checkbox" name="is_primary"/>Photo principale</label><button className="button secondary" disabled={photoBusy}>{photoBusy ? 'Envoi…' : 'Téléverser la photo'}</button></form></section>
          <section className="panel"><div className="panel-heading"><div><h3>Historique des pesées</h3><p>{rabbit.weights?.length || 0} enregistrement(s)</p></div></div>{rabbit.weights?.length ? <div className="history-list">{rabbit.weights.map(weight => <div className="history-row" key={weight.id}><span className="history-dot"/><div><strong>{displayWeight(weight.weight_grams)}</strong><small>{new Date(weight.measured_at).toLocaleString('fr-FR')}</small>{weight.notes && <p>{weight.notes}</p>}</div></div>)}</div> : <div className="small-empty">Aucune pesée enregistrée.</div>}</section>
        </div>
      </div>
      <section className="panel photo-panel"><div className="panel-heading"><div><h3>Photos</h3><p>{rabbit.photos?.length || 0} photo(s)</p></div></div>{rabbit.photos?.length ? <div className="rabbit-photos">{rabbit.photos.map(photo => <figure key={photo.id}><img src={photo.image?.startsWith('http') ? photo.image : `${API_URL.replace(/\/api\/?$/, '')}${photo.image}`} alt={photo.caption || rabbit.rabbit_code}/><figcaption>{photo.caption || 'Sans légende'}{photo.is_primary && <span className="status-pill positive">Principale</span>}</figcaption></figure>)}</div> : <div className="small-empty">Aucune photo ajoutée.</div>}</section>
      <section className="panel detail-history"><div className="panel-heading"><div><h3>Historique des statuts</h3><p>Événements enregistrés</p></div></div>{rabbit.status_history?.length ? <div className="history-list">{rabbit.status_history.map(item => <div className="history-row" key={item.id}><span className="history-dot"/><div><strong>{item.previous_status || 'Création'} → {item.new_status}</strong><small>{new Date(item.changed_at).toLocaleString('fr-FR')}</small>{item.note && <p>{item.note}</p>}</div></div>)}</div> : <div className="small-empty">Aucun changement de statut enregistré.</div>}</section>
    </>}
    {toast && <div className="toast"><Check size={16}/>{toast}</div>}
  </>
}

function FeedPage() {
  const [types, setTypes] = useState([])
  const [moves, setMoves] = useState([])
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const [toast, setToast] = useState('')
  const [mode, setMode] = useState('purchase')
  const load = useCallback(async () => {
    const [typeResponse, movementResponse] = await Promise.all([
      api.list('/feeding/types/'),
      api.list('/feeding/movements/'),
    ])
    const items = data => Array.isArray(data) ? data : data.results || []
    return { types: items(typeResponse.data), moves: items(movementResponse.data) }
  }, [])
  const applyLoad = useCallback(({ types: nextTypes, moves: nextMoves }) => {
    setTypes(nextTypes)
    setMoves(nextMoves)
    setError('')
  }, [])
  const showLoadError = useCallback(err => setError(errorText(err)), [])
  const refresh = useCallback(() => {
    load().then(applyLoad).catch(showLoadError)
  }, [load, applyLoad, showLoadError])

  useEffect(() => {
    load().then(applyLoad).catch(showLoadError)
    window.addEventListener('lapins-refresh', refresh)
    return () => window.removeEventListener('lapins-refresh', refresh)
  }, [load, applyLoad, showLoadError, refresh])

  const submit = async event => {
    event.preventDefault()
    setError('')
    const form = event.currentTarget
    const fields = new FormData(form)
    const body = {
      feed_type: Number(fields.get('feed_type')),
      quantity: Number(fields.get('quantity')),
      movement_date: fields.get('movement_date'),
      notes: fields.get('notes') || '',
    }
    if (mode === 'purchase') {
      body.unit_cost = Number(fields.get('unit_cost'))
      body.supplier = fields.get('supplier') || ''
    }
    setBusy(true)
    try {
      await api.create(mode === 'purchase' ? '/feeding/purchases/' : '/feeding/consumptions/', body)
      setToast(mode === 'purchase' ? 'Achat enregistré.' : 'Consommation enregistrée.')
      form.reset()
      refresh()
      window.setTimeout(() => setToast(''), 3000)
    } catch (err) {
      setError(errorText(err))
    } finally {
      setBusy(false)
    }
  }

  return <>
    <PageHeading eyebrow="GESTION DES STOCKS" title="Alimentation" subtitle="Suivez les aliments, les achats, les consommations et les mouvements." action={<NavLink to="/feeding/types" className="button secondary">Gérer les aliments</NavLink>}/>
    {error && <div className="alert error">{error}</div>}
    <div className="feed-layout">
      <section className="panel settings-card">
        <div className="settings-intro"><div className="panel-icon orange"><Apple size={18}/></div><div><h3>{mode === 'purchase' ? 'Enregistrer un achat' : 'Enregistrer une consommation'}</h3><p>Le stock sera modifié après confirmation de l’API.</p></div></div>
        <div className="feed-tabs"><button className={mode === 'purchase' ? 'selected' : ''} onClick={() => setMode('purchase')}>Achat</button><button className={mode === 'consume' ? 'selected' : ''} onClick={() => setMode('consume')}>Consommation</button></div>
        <form className="settings-form" onSubmit={submit}>
          <label>Aliment<select name="feed_type" required defaultValue=""><option value="" disabled>Choisir…</option>{types.map(item => <option key={item.id} value={item.id}>{item.name} · {item.current_stock} kg</option>)}</select></label>
          <label>Quantité (kg)<input type="number" name="quantity" min="0.001" step="0.001" required/></label>
          {mode === 'purchase' && <><label>Coût unitaire (FCFA/kg)<input type="number" name="unit_cost" min="0" step="0.01" required/></label><label>Fournisseur<input name="supplier"/></label></>}
          <label>Date<input type="date" name="movement_date" defaultValue={new Date().toISOString().slice(0, 10)} required/></label>
          <label>Notes<textarea name="notes" rows="2"/></label>
          <button className="button primary" disabled={busy}>{busy ? 'Enregistrement…' : 'Confirmer'}</button>
        </form>
      </section>
      <section className="panel table-panel">
        <div className="table-toolbar"><div><h3>Stocks actuels</h3><p>{types.length} types d’aliments</p></div></div>
        <div className="table-scroll"><table><thead><tr><th>Aliment</th><th>Stock</th><th>Seuil</th><th>Coût moyen</th></tr></thead><tbody>{types.map(item => <tr key={item.id}><td data-label="Aliment">{item.name}</td><td data-label="Stock">{item.current_stock} kg</td><td data-label="Seuil">{item.minimum_stock} kg</td><td data-label="Coût">{item.average_cost} FCFA</td></tr>)}</tbody></table></div>
      </section>
    </div>
    <section className="panel table-panel recent-movements">
      <div className="table-toolbar"><div><h3>Historique des mouvements</h3><p>Achats et consommations confirmés</p></div></div>
      <div className="table-scroll"><table><thead><tr><th>Date</th><th>Aliment</th><th>Type</th><th>Quantité</th><th>Coût</th><th>Fournisseur</th></tr></thead><tbody>{moves.map(item => <tr key={item.id}><td data-label="Date">{item.movement_date}</td><td data-label="Aliment">{item.feed_name}</td><td data-label="Type">{item.movement_label || item.movement_type}</td><td data-label="Quantité">{item.quantity} kg</td><td data-label="Coût">{item.total_cost ?? '—'}</td><td data-label="Fournisseur">{item.supplier || '—'}</td></tr>)}</tbody></table></div>
      {!moves.length && <div className="empty-state compact-empty"><strong>Aucun mouvement</strong><span>Les opérations apparaîtront après leur confirmation.</span></div>}
    </section>
    {toast && <div className="toast"><Check size={16}/>{toast}</div>}
  </>
}
function TransferPage() {
  const [busy, setBusy] = useState(false)
  const [result, setResult] = useState('')
  const submit = async event => {
    event.preventDefault()
    const form = event.currentTarget
    const fields = new FormData(form)
    setBusy(true)
    setResult('')
    try {
      await http.post(`/cages/assignments/${fields.get('assignment')}/transfer/`, {
        destination_id: Number(fields.get('destination_id')),
        reason: fields.get('reason') || 'Transfert',
        notes: fields.get('notes') || '',
      })
      setResult('Transfert confirmé.')
      form.reset()
    } catch (error) {
      setResult(errorText(error))
    } finally {
      setBusy(false)
    }
  }
  return <>
    <section className="panel transfer-panel">
      <div className="settings-intro"><div className="panel-icon blue"><Warehouse size={18}/></div><div><h3>Transférer un lapin</h3><p>Les listes ne proposent que les affectations en cours et les compartiments avec une place libre.</p></div></div>
      <form className="transfer-form" onSubmit={submit}>
        <RelationSelect configKey="transfer" name="assignment" label="Affectation active" required/>
        <RelationSelect configKey="transfer" name="destination_id" label="Compartiment de destination" required/>
        <label>Motif<input name="reason" defaultValue="Transfert"/></label>
        <label>Notes<input name="notes"/></label>
        <button className="button primary" disabled={busy}>{busy ? 'Transfert…' : 'Confirmer le transfert'}</button>
      </form>
      {result && <div className={`alert ${result.startsWith('Transfert confirmé') ? '' : 'error'}`}>{result}</div>}
    </section>
    <ResourcePage configKey="assignments"/>
  </>
}
function BreedingPage() {
  const location = useLocation()
  const requested = new URLSearchParams(location.search).get('view')
  const key = ['matings', 'pregnancies', 'litters', 'weanings'].includes(requested) ? requested : 'matings'
  const [busy, setBusy] = useState(false)
  const [message, setMessage] = useState('')
  const [messageError, setMessageError] = useState(false)

  const register = async event => {
    event.preventDefault()
    const litterId = new FormData(event.currentTarget).get('litter')
    setBusy(true)
    setMessage('')
    setMessageError(false)
    try {
      const { data } = await http.post(`/breeding/litters/${litterId}/register-kits/`, {})
      setMessage(data.message || `${data.count} lapereaux créés.`)
      window.dispatchEvent(new Event('lapins-refresh'))
    } catch (err) {
      setMessage(errorText(err))
      setMessageError(true)
    } finally {
      setBusy(false)
    }
  }

  return <>
    <PageHeading eyebrow="SUIVI DU CHEPTEL" title="Reproduction" subtitle="Suivez les accouplements, gestations, portées et sevrages."/>
    <div className="breeding-tabs" aria-label="Étapes de reproduction">{[['matings', 'Accouplements'], ['pregnancies', 'Gestations'], ['litters', 'Portées'], ['weanings', 'Sevrages']].map(([value, label]) => <NavLink key={value} to={`/breeding?view=${value}`} className={key === value ? 'selected' : ''}>{label}</NavLink>)}</div>
    {key === 'litters' && <form className="panel litter-register" onSubmit={register}>
      <RelationSelect configKey="weanings" name="litter" label="Portée à enregistrer" required/>
      <button className="button primary" disabled={busy}>{busy ? 'Création…' : 'Créer les lapereaux dans le cheptel'}</button>
      {message && <span className={`litter-message ${messageError ? 'error' : ''}`} role={messageError ? 'alert' : 'status'}>{message}</span>}
    </form>}
    <ResourcePage configKey={key} showHeading={false}/>
  </>
}

function HealthPage() {
  const [data, setData] = useState(null)
  const [error, setError] = useState('')
  useEffect(() => {
    let active = true
    api.dashboard()
      .then(response => { if (active) setData(response.data.health) })
      .catch(err => { if (active) setError(errorText(err)) })
    return () => { active = false }
  }, [])
  return <>
    <PageHeading eyebrow="SUIVI VÉTÉRINAIRE" title="Santé" subtitle="Planifiez les soins et gardez l’historique sanitaire de chaque lapin."/>
    {error && <div className="alert error">{error}</div>}
    <div className="metrics-grid health-metrics">
      <Metric label="Soins à venir" value={data?.upcoming_records ?? '—'} hint="Dans les 30 prochains jours" icon={CalendarDays}/>
      <Metric label="Soins en retard" value={data?.overdue_records ?? '—'} hint="À traiter" icon={Bell} tone="gold"/>
      <Metric label="Dépenses du mois" value={data?.monthly_cost ?? '—'} hint="FCFA" icon={Coins} tone="blue"/>
    </div>
    <ResourcePage configKey="health" showHeading={false}/>
  </>
}
function SettingsPage({ notify }) {
  const [current, setCurrent] = useState('')
  const [next, setNext] = useState('')
  const [confirm, setConfirm] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const [backupBusy, setBackupBusy] = useState(false)
  const [weightUnit, setWeightUnit] = useState(() => localStorage.getItem('lapins_weight_unit') || 'g')
  const [installAvailable, setInstallAvailable] = useState(Boolean(window.lapinsInstallEvent))

  useEffect(() => {
    const handler = () => setInstallAvailable(Boolean(window.lapinsInstallEvent))
    window.addEventListener('lapins-install-available', handler)
    return () => window.removeEventListener('lapins-install-available', handler)
  }, [])

  const changePin = async event => {
    event.preventDefault()
    setError('')
    if (!/^\d{6}$/.test(current) || !/^\d{6}$/.test(next)) { setError('Les PIN doivent contenir six chiffres.'); return }
    if (next !== confirm) { setError('Les nouveaux PIN ne correspondent pas.'); return }
    setBusy(true)
    try {
      const { data } = await http.post('/auth/change-pin/', { current_pin: current, new_pin: next, new_confirmation: confirm })
      tokenStore.set(data.token)
      notify(data.detail || 'PIN modifié.')
      setCurrent('')
      setNext('')
      setConfirm('')
    } catch (err) {
      setError(errorText(err))
    } finally {
      setBusy(false)
    }
  }

  const downloadBackup = async () => {
    setBackupBusy(true)
    try {
      const { data } = await http.get('/dashboard/backup/', { responseType: 'blob' })
      const url = URL.createObjectURL(data)
      const link = document.createElement('a')
      link.href = url
      link.download = `lapinsgestion-sauvegarde-${new Date().toISOString().slice(0, 10)}.json`
      document.body.appendChild(link)
      link.click()
      link.remove()
      URL.revokeObjectURL(url)
      notify('Sauvegarde JSON téléchargée.')
    } catch {
      setError('La sauvegarde n’a pas pu être téléchargée.')
    } finally {
      setBackupBusy(false)
    }
  }

  const install = async () => {
    const promptEvent = window.lapinsInstallEvent
    if (!promptEvent) return
    promptEvent.prompt()
    await promptEvent.userChoice
    window.lapinsInstallEvent = null
    setInstallAvailable(false)
  }

  return <>
    <PageHeading eyebrow="PRÉFÉRENCES" title="Paramètres" subtitle="Sécurité, affichage et sauvegarde de votre espace."/>
    <div className="settings-grid">
      <section className="panel settings-card">
        <div className="settings-intro"><div className="panel-icon mint"><ShieldCheck size={19}/></div><div><h3>Modifier le code PIN</h3><p>Votre PIN reste chiffré côté serveur.</p></div></div>
        <form className="settings-form" onSubmit={changePin}>
          {[['PIN actuel', current, setCurrent], ['Nouveau PIN', next, setNext], ['Confirmer le nouveau PIN', confirm, setConfirm]].map(([label, value, setter]) => <label key={label}>{label}<input type="password" inputMode="numeric" maxLength={6} value={value} onChange={event => setter(event.target.value.replace(/\D/g, '').slice(0, 6))} required/></label>)}
          {error && <div className="alert error">{error}</div>}
          <button className="button primary" disabled={busy}>{busy ? 'Mise à jour…' : 'Modifier le PIN'}</button>
        </form>
      </section>
      <section className="panel settings-card">
        <div className="settings-intro"><div className="panel-icon blue"><Settings size={19}/></div><div><h3>Préférences d’affichage</h3><p>Enregistrées dans ce navigateur.</p></div></div>
        <div className="settings-form">
          <label>Unité des poids<select value={weightUnit} onChange={event => { setWeightUnit(event.target.value); localStorage.setItem('lapins_weight_unit', event.target.value) }}><option value="g">Grammes (g)</option><option value="kg">Kilogrammes (kg)</option></select></label>
        </div>
      </section>
      <section className="panel settings-card">
        <div className="settings-intro"><div className="panel-icon lavender"><Activity size={19}/></div><div><h3>Sauvegarde des données</h3><p>Export JSON des données métier; comptes et jetons exclus.</p></div></div>
        <div className="settings-actions"><button className="button secondary" onClick={downloadBackup} disabled={backupBusy}>{backupBusy ? 'Préparation…' : 'Télécharger une sauvegarde'}</button>{installAvailable && <button className="button primary" onClick={install}>Installer l’application</button>}</div>
      </section>
      <section className="panel settings-card">
        <div className="settings-intro"><div className="panel-icon blue"><Activity size={19}/></div><div><h3>Connexion API</h3><p>Adresse configurée : {API_URL}</p><p className="muted">Modifiable avec la variable VITE_API_URL.</p></div></div>
      </section>
      <div className="alert warning settings-warning"><CircleHelp size={17}/><div><strong>Mode hors ligne</strong><p>L’application peut ouvrir son interface hors ligne. Les modifications métier nécessitent une connexion; aucune file différée ni réponse sensible de l’API n’est mise en cache.</p></div></div>
    </div>
  </>
}
function NotFound(){return <div className="not-found"><span>404</span><h1>Page introuvable</h1><p>Cette page n’existe pas dans LapinsGestion.</p><NavLink to="/" className="button primary">Retour au tableau de bord</NavLink></div>}
function AppContent(){const auth=useAuth();const navigate=useNavigate();const [notice,setNotice]=useState('');const notify=useCallback(m=>{setNotice(m);window.setTimeout(()=>setNotice(''),3200)},[]);const signOut=async()=>{await auth.signOut();navigate('/login')};return <>{auth.token?<Shell onSignOut={signOut} notify={notify}><Routes><Route path="/" element={<Dashboard/>}/><Route path="/rabbits" element={<ResourcePage configKey="rabbits"/>}/><Route path="/rabbits/:id" element={<RabbitDetail/>}/><Route path="/cages" element={<CagesPage/>}/><Route path="/cages/buildings" element={<ResourcePage configKey="buildings"/>}/><Route path="/cages/cages" element={<ResourcePage configKey="cages"/>}/><Route path="/cages/compartments" element={<ResourcePage configKey="compartments"/>}/><Route path="/cages/assignments" element={<TransferPage/>}/><Route path="/cages/cleanings" element={<ResourcePage configKey="cleanings"/>}/><Route path="/feeding" element={<FeedPage/>}/><Route path="/feeding/types" element={<ResourcePage configKey="feeding"/>}/><Route path="/health" element={<HealthPage/>}/><Route path="/finance" element={<FinancePage/>}/><Route path="/finance/transactions" element={<ResourcePage configKey="finance"/>}/><Route path="/finance/categories" element={<ResourcePage configKey="categories"/>}/><Route path="/breeding" element={<BreedingPage/>}/><Route path="/settings" element={<SettingsPage notify={notify}/>}/><Route path="*" element={<NotFound/>}/></Routes></Shell>:<Routes><Route path="/login" element={<Login onLogin={auth.setToken}/>}/><Route path="*" element={<NavigateTo to="/login"/>}/></Routes>}{notice&&<div className="toast global-toast"><Check size={16}/>{notice}</div>}</>}
function NavigateTo({to}){const navigate=useNavigate();useEffect(()=>navigate(to,{replace:true}),[navigate,to]);return null}
export default function App(){return <BrowserRouter><AppContent/></BrowserRouter>}
