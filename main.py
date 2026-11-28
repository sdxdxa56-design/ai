export default {
  async scheduled(event, env, ctx) {
    const keys = env.INSTABOX_API_KEY.split(','); // لدعم عدة مفاتيح
    for (const key of keys) {
      const machineIds = env.INSTABOX_MACHINE_ID.split(',');
      for (const machineId of machineIds) {
        try {
          const response = await fetch(`https://api.instabox.sh/v1/machines/${machineId}/activity-lease`, {
            method: 'POST',
            headers: {
              'Authorization': `Bearer ${key.trim()}`,
              'Content-Type': 'application/json'
            },
            body: JSON.stringify({ ttl_seconds: 1800 }) // طلب عقد إيجار لمدة 30 دقيقة
          });
          console.log(`Lease renewed for ${machineId}: ${response.status}`);
        } catch (e) {
          console.error(`Error renewing lease for ${machineId}:`, e);
        }
      }
    }
  }
};
