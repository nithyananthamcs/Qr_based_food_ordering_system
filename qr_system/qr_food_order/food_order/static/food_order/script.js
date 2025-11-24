
document.addEventListener('DOMContentLoaded', function(){
  
  const countSpan = document.getElementById('cart-count');
  if(countSpan && !countSpan.textContent){
    const cart = sessionStorage.getItem('cart_count') || 0;
    countSpan.textContent = cart;
  }
});