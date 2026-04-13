import { useState } from 'react'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, ReferenceLine } from 'recharts'
import './App.css'

function App() {
  const [startCompound, setStartCompound] = useState('MEDIUM')
  const [nextCompound, setNextCompound] = useState('SOFT')
  const [pitLap, setPitLap] = useState(20)
  const [chartData, setChartData] = useState([])
  const [loading, setLoading] = useState(false)

  
  const determineApiUrl = async () => {
    const localUrl = "http://localhost:8000/api/predict";
    const azureUrl = "http://20.199.138.18:8000/api/predict"; 

    try {
      
      const controller = new AbortController();
      const id = setTimeout(() => controller.abort(), 1500); 
      
      
      await fetch(`${localUrl}?tire_age=1&compound=SOFT`, { signal: controller.signal });
      clearTimeout(id);
      
      console.log("🚀 LOKÁLIS API használata (Gyorsabb válaszidő)!");
      return localUrl;
    } catch (error) {
      
      console.log("☁️ AZURE API használata (A lokális Docker nem fut)!");
      return azureUrl;
    }
  };

  
  const fetchPrediction = async (baseUrl, age, compound) => {
    try {
      const response = await fetch(`${baseUrl}?tire_age=${age}&compound=${compound}`)
      const data = await response.json()
      return data.predicted_lap_duration_seconds
    } catch (error) {
      console.error("API hiba:", error)
      return null
    }
  }

  
  const runSimulation = async () => {
    setLoading(true)
    
    
    const activeApiUrl = await determineApiUrl();

    const promises = []

    for (let lap = 1; lap <= 40; lap++) {
      promises.push((async () => {
        // Mindenhova beillesztjük az 'activeApiUrl'-t
        const stayOutTime = await fetchPrediction(activeApiUrl, lap, startCompound)

        let strategyTime
        if (lap < pitLap) {
          strategyTime = await fetchPrediction(activeApiUrl, lap, startCompound)
        } else if (lap === parseInt(pitLap)) {
          strategyTime = (await fetchPrediction(activeApiUrl, 0, nextCompound)) + 24.0
        } else {
          strategyTime = await fetchPrediction(activeApiUrl, lap - pitLap, nextCompound)
        }

        return {
          lap: lap,
          kintMaradas: parseFloat(stayOutTime.toFixed(3)),
          csere: parseFloat(strategyTime.toFixed(3))
        }
      })())
    }

    const results = await Promise.all(promises)
    results.sort((a, b) => a.lap - b.lap)
    
    setChartData(results)
    setLoading(false)
  }

  return (
    <div className="dashboard-container">
      <h1>Race Strategy Optimization</h1>
      
      <div className="controls">
        <div className="input-group">
          <label>1. Etap Keverék</label>
          <select value={startCompound} onChange={(e) => setStartCompound(e.target.value)}>
            <option value="SOFT">SOFT (Piros)</option>
            <option value="MEDIUM">MEDIUM (Sárga)</option>
            <option value="HARD">HARD (Fehér)</option>
          </select>
        </div>

        <div className="input-group">
          <label>Tervezett Boxkiállás (Kör)</label>
          <input 
            type="number" 
            value={pitLap} 
            onChange={(e) => setPitLap(e.target.value)}
            min="5"
            max="35"
          />
        </div>

        <div className="input-group">
          <label>2. Etap Keverék</label>
          <select value={nextCompound} onChange={(e) => setNextCompound(e.target.value)}>
            <option value="SOFT">SOFT (Piros)</option>
            <option value="MEDIUM">MEDIUM (Sárga)</option>
            <option value="HARD">HARD (Fehér)</option>
          </select>
        </div>
      </div>

      <button onClick={runSimulation} disabled={loading}>
        {loading ? 'SIMULATING 40 LAPS...' : 'RUN STRATEGY'}
      </button>

      {chartData.length > 0 && (
        <div className="chart-wrapper">
          <h3 className="chart-title">Lap Time Degradation & Pit Window</h3>
          <ResponsiveContainer width="100%" height={350}>
            <LineChart data={chartData} margin={{ top: 20, right: 30, left: 0, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#333" />
              <XAxis dataKey="lap" stroke="#aaa" label={{ value: 'Kör', position: 'insideBottomRight', offset: 0 }} />
            
              <YAxis stroke="#aaa" domain={['auto', 'auto']} />
              <Tooltip 
                contentStyle={{ backgroundColor: '#111', borderColor: '#444', color: '#fff' }} 
                itemStyle={{ fontWeight: 'bold' }}
              />
              <Legend />
             
              <Line type="monotone" dataKey="kintMaradas" name="Kint maradás" stroke="#ffffff" strokeWidth={3} dot={false} />
              
              <Line type="monotone" dataKey="csere" name="Csere stratégia" stroke="#EF1A2D" strokeWidth={3} dot={false} />
             
              <ReferenceLine x={parseInt(pitLap)} stroke="#FFF200" strokeDasharray="3 3" label={{ position: 'top', value: 'PIT STOP', fill: '#FFF200' }} />
            </LineChart>
          </ResponsiveContainer>
        </div>
        
      )}
      {chartData.length > 0 && (
        <div className="info-panel">
          <h3>🎓 Útmutató a Vizsgabizottság számára</h3>
          
          <div className="info-grid">
            <div className="info-card">
              <h4>🏁 A Probléma</h4>
              <p>A Forma-1-ben a gumik körönként kopnak (degradálódnak), így az autó egyre lassabb lesz. A kerékcsere (Boxkiállás) friss, gyors gumit ad, de kb. 24 másodperc időbüntetéssel jár.</p>
            </div>
            
            <div className="info-card">
              <h4>🧠 A machine learning modell Szerepe (XGBoost)</h4>
              <p>A modell tanítása (Training) lokális környezetben történt, de a predikciós kiszolgálás (Inference) mikroszolgáltatásként az Azure felhőben fut.</p>
            </div>

            <div className="info-card">
              <h4>📊 A Grafikon Értelmezése</h4>
              <p>
                <span style={{color: '#ffffff', fontWeight: 'bold'}}>Fehér vonal:</span> Ha a pilóta kint marad az eredeti, kopó gumin.<br/>
                <span style={{color: '#EF1A2D', fontWeight: 'bold'}}>Piros vonal:</span> A szimulált kerékcsere. A nagy "tüske" a 24 mp-es boxkiállás vesztesége. Ahol a piros vonal a fehér <b>alá</b> ér (Crossover), onnantól a friss gumival a pilóta gyorsabb, és elkezdi visszahozni az elvesztegetett időt.
              </p>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default App