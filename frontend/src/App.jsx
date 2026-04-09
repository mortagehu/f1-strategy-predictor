import { useState } from 'react'
import './App.css'

function App() {
  const [tireAge, setTireAge] = useState(12)
  const [compound, setCompound] = useState('SOFT')
  const [lapTime, setLapTime] = useState(null)
  const [loading, setLoading] = useState(false)

  const fetchPrediction = async () => {
    setLoading(true)
    try {
      
      const response = await fetch(`http://20.199.138.18:8000/api/predict?tire_age=${tireAge}&compound=${compound}`)
      
      if (!response.ok) {
        throw new Error("Hálózati hiba történt")
      }
      
      const data = await response.json()
      
      setLapTime(data.predicted_lap_duration_seconds.toFixed(3)) 
    } catch (error) {
      console.error("Hiba:", error)
      setLapTime("ERROR")
    }
    setLoading(false)
  }

  return (
    <div className="dashboard-container">
      <h1>Race Strategy Predictor</h1>
      
      <div className="input-group">
        <label>Tire Age (Laps)</label>
        <input 
          type="number" 
          value={tireAge} 
          onChange={(e) => setTireAge(e.target.value)}
          min="0"
          max="50"
        />
      </div>

      <div className="input-group">
        <label>Compound</label>
        <select value={compound} onChange={(e) => setCompound(e.target.value)}>
          <option value="SOFT">SOFT (Piros)</option>
          <option value="MEDIUM">MEDIUM (Sárga)</option>
          <option value="HARD">HARD (Fehér)</option>
        </select>
      </div>

      <button onClick={fetchPrediction} disabled={loading}>
        {loading ? 'Calculating...' : 'Run Simulation'}
      </button>

      {lapTime && (
        <div className="result-box">
          <label>Predicted Lap Time</label>
          <p className="lap-time">{lapTime}s</p>
        </div>
      )}
    </div>
  )
}

export default App