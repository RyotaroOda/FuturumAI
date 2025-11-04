// frontend/src/lib/dataClient.ts
// #region 型定義
export interface TypeChart {
    dataVersion: string;
    generation: number;
    regulationTags: string[];
    types: string[];
    effectiveness: {
      [attackingType: string]: {
        [defendingType: string]: number;
      };
    };
  }
  // #endregion
  
  // #region データ取得関数
  /**
   * public/data ディレクトリから typechart.json を非同期で取得します。
   * @returns タイプ相性表のデータ
   */
  export const fetchTypeChart = async (): Promise<TypeChart> => {
    // INFO: Viteでは、publicディレクトリ内のファイルはルートからの絶対パスでアクセスできる
    const response = await fetch('/data/catalog/typechart.json');
    if (!response.ok) {
      throw new Error('Failed to fetch typechart.json');
    }
    const data = await response.json();
    return data;
  };
  // #endregion