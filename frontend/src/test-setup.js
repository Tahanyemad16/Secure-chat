import { vi, afterEach } from 'vitest';
import { cleanup } from '@testing-library/react';
Object.defineProperty(window,'matchMedia',{writable:true,value:vi.fn(query=>({matches:false,media:query,addEventListener:vi.fn(),removeEventListener:vi.fn()}))});
Element.prototype.scrollIntoView=vi.fn();
HTMLDialogElement.prototype.showModal=function(){this.open=true};
HTMLDialogElement.prototype.close=function(){this.open=false;this.dispatchEvent(new Event('close'))};
afterEach(()=>{cleanup();localStorage.clear();vi.restoreAllMocks()});
