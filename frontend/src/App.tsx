// frontend/src/App.tsx
// #region インポート
import { useState, useEffect } from 'react';
import './App.css';
import { fetchTypeChart, type TypeChart } from './lib/dataClient';
// #endregion

// #region メインコンポーネント
function App() {
  // #region 状態管理
  const [typeChart, setTypeChart] = useState<TypeChart | null>(null);
  const [error, setError] = useState<string | null>(null);
  // #endregion

  // #region 副作用フック
  useEffect(() => {
    const loadData = async () => {
      try {
        const data = await fetchTypeChart();
        setTypeChart(data);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'An unknown error occurred');
      }
    };
    loadData();
  }, []);
  // #endregion

  // #region レンダリング
  if (error) {
    return <div className="error">Error: {error}</div>;
  }

  if (!typeChart) {
    return <div>Loading...</div>;
  }

  const { types, effectiveness } = typeChart;

  return (
    <div className="App">
      <h1>Pokemon Type Chart (Gen {typeChart.generation})</h1>
      <div className="table-container">
        <table>
          <thead>
            <tr>
              <th>Attacking ＼ Defending</th>
              {types.map((type) => (
                <th key={type}>{type}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {types.map((attackingType) => (
              <tr key={attackingType}>
                <th>{attackingType}</th>
                {types.map((defendingType) => {
                  const multiplier = effectiveness[attackingType]?.[defendingType] ?? 1;
                  return (
                    <td key={defendingType} className={`eff-${multiplier.toString().replace('.', '_')}`}>
                      {multiplier}
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
  // #endregion
}
// #endregion

export default App;