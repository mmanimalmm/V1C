// Aggregate opens only. Keep browsing independent of analytics availability.
window.v1cStats = (() => {
  const url = "https://orrkiicuvrjtqkiwzdok.supabase.co/rest/v1/rpc/";
  const apikey = "sb_publishable_u5Lg2AFC0gFsUGp9VND1pw_O8NF4hsc";
  const headers = {apikey, "Content-Type":"application/json"};
  async function totals(){
    const res = await fetch(url+"v1c_totals", {method:"POST",headers,body:"{}",referrerPolicy:"no-referrer",signal:AbortSignal.timeout(7000)});
    if(!res.ok)throw Error("통계 응답 "+res.status);
    return res.json();
  }
  function record(id){
    if(location.hostname!=="mmanimalmm.github.io")return;
    fetch(url+"v1c_open",{method:"POST",headers,body:JSON.stringify({key_id:id}),
      referrerPolicy:"no-referrer",keepalive:true}).catch(()=>{});
  }
  return {record,totals};
})();
