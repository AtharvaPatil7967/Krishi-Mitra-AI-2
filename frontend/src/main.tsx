import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App'
import './styles.css'
import './farmer-experience.css'
import { getHealth } from './services/api'

if(!location.hash||location.hash==='#overview') void getHealth().catch(()=>undefined)
ReactDOM.createRoot(document.getElementById('root')!).render(<React.StrictMode><App /></React.StrictMode>)
