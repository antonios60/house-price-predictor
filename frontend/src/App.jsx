import React, { useState } from 'react';
import axios from 'axios';

function App() {
  const [formData, setFormData] = useState({
    location: 'other',
    carpet_area_sqft: 1000,
    floor_num: 1,
    bathroom: 2,
    balcony: 1,
    furnishing: 'Semi-Furnished',
    transaction: 'Resale',
    ownership: 'Freehold',
    facing: 'East'
  });

  const [prediction, setPrediction] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    setPrediction(null);

    try {
      const response = await axios.post('http://127.0.0.1:8000/predict', {
        ...formData,
        carpet_area_sqft: parseFloat(formData.carpet_area_sqft),
        floor_num: parseInt(formData.floor_num),
        bathroom: parseInt(formData.bathroom),
        balcony: parseInt(formData.balcony)
      });
      setPrediction(response.data);
    } catch (err) {
      setError('حدث خطأ أثناء الاتصال بالسيرفر. تأكد أن الـ Backend شغال!');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-900 text-white flex items-center justify-center p-6">
      <div className="max-w-2xl w-full bg-slate-800 rounded-2xl shadow-xl p-8 border border-slate-700">
        <h1 className="text-3xl font-bold text-center text-blue-400 mb-2">🏠 House Price Predictor</h1>
        <p className="text-slate-400 text-center mb-8">أدخل تفاصيل العقار للحصول على التقييم المتوقع</p>

        <form onSubmit={handleSubmit} className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm text-slate-300 mb-1">المساحة (SqFt)</label>
            <input type="number" name="carpet_area_sqft" value={formData.carpet_area_sqft} onChange={handleChange} className="w-full bg-slate-700 border border-slate-600 rounded-lg p-2.5 text-white focus:outline-none focus:border-blue-500" required />
          </div>

          <div>
            <label className="block text-sm text-slate-300 mb-1">الدور</label>
            <input type="number" name="floor_num" value={formData.floor_num} onChange={handleChange} className="w-full bg-slate-700 border border-slate-600 rounded-lg p-2.5 text-white focus:outline-none focus:border-blue-500" required />
          </div>

          <div>
            <label className="block text-sm text-slate-300 mb-1">عدد الحمامات</label>
            <input type="number" name="bathroom" value={formData.bathroom} onChange={handleChange} className="w-full bg-slate-700 border border-slate-600 rounded-lg p-2.5 text-white focus:outline-none focus:border-blue-500" required />
          </div>

          <div>
            <label className="block text-sm text-slate-300 mb-1">عدد البلكونات</label>
            <input type="number" name="balcony" value={formData.balcony} onChange={handleChange} className="w-full bg-slate-700 border border-slate-600 rounded-lg p-2.5 text-white focus:outline-none focus:border-blue-500" required />
          </div>

          <div>
            <label className="block text-sm text-slate-300 mb-1">الفرش (Furnishing)</label>
            <select name="furnishing" value={formData.furnishing} onChange={handleChange} className="w-full bg-slate-700 border border-slate-600 rounded-lg p-2.5 text-white focus:outline-none focus:border-blue-500">
              <option value="Furnished">Furnished</option>
              <option value="Semi-Furnished">Semi-Furnished</option>
              <option value="Unfurnished">Unfurnished</option>
            </select>
          </div>

          <div>
            <label className="block text-sm text-slate-300 mb-1">نوع المعاملة (Transaction)</label>
            <select name="transaction" value={formData.transaction} onChange={handleChange} className="w-full bg-slate-700 border border-slate-600 rounded-lg p-2.5 text-white focus:outline-none focus:border-blue-500">
              <option value="Resale">Resale</option>
              <option value="New Property">New Property</option>
            </select>
          </div>

          <div className="md:col-span-2 mt-4">
            <button type="submit" disabled={loading} className="w-full bg-blue-600 hover:bg-blue-500 text-white font-bold py-3 rounded-lg transition duration-200 shadow-lg cursor-pointer">
              {loading ? 'جاري الحساب...' : 'حساب السعر المتوقع 🚀'}
            </button>
          </div>
        </form>

        {error && <div className="mt-6 p-4 bg-red-900/50 border border-red-500 rounded-lg text-red-300 text-center">{error}</div>}

        {prediction && (
          <div className="mt-6 p-6 bg-emerald-900/40 border border-emerald-500 rounded-xl text-center">
            <h2 className="text-lg text-emerald-400 font-semibold">السعر المتوقع للعقار:</h2>
            <p className="text-4xl font-extrabold text-white mt-2">{prediction.formatted_price}</p>
          </div>
        )}
      </div>
    </div>
  );
}

export default App;