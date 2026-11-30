"""Independent FIR teaching examples and numerical feasibility evidence.
Runs only this section; double precision is not an interval-arithmetic proof.
"""
from pathlib import Path
import json
import numpy as np
import scipy
from scipy.signal import remez,freqz
from scipy.optimize import linprog
from numpy.polynomial import Chebyshev
OUT=Path(__file__).resolve().parent
checks=[]
def close(label,got,want,tol=1e-10):
 error=float(np.max(np.abs(np.asarray(got)-np.asarray(want))))
 assert error<tol,(label,error,tol)
 checks.append({'case':label,'max_absolute_error':error,'tolerance':tol})
def require(label,condition):
 assert condition,label
 checks.append({'case':label,'result':'PASS'})
def run():
 # Five-tap pairing checked with actual complex exponentials, not the same formula twice.
 w=np.linspace(0,np.pi,1001)
 for b in [np.array([1,4,6,4,1])/16,np.array([1,2,3,2,1])/9]:
  H=np.exp(-1j*w[:,None]*np.arange(5))@b
  A=b[2]+2*b[1]*np.cos(w)+2*b[0]*np.cos(2*w)
  close('五抽头配对'+str(b[0]),H,np.exp(-2j*w)*A)
  close('零相位实函数'+str(b[0]),(H*np.exp(2j*w)).imag,0)
 close('起步01带边',freqz(np.array([1,2,3,2,1])/9,worN=np.array([0,np.pi/2,np.pi]))[1]*np.exp(2j*np.array([0,np.pi/2,np.pi])),[1,1/9,1/9])
 close('五抽头样本延迟换秒',2/8000,.00025)
 close('误差比例',np.array([.012,.003])/np.array([.02,.002]),[.6,1.5])
 close('相对权重最大值',max(np.array([.012,.003])*[1,10]),.03)
 close('相对权重合格线',1/50,.02)
 # Solve the hand-written exchange equations independently.
 trials=[]
 for F,expect in [(np.array([0,np.pi/4,np.pi]),[(6-np.sqrt(2))/8,.5,(2-np.sqrt(2))/8]),(np.array([0,np.pi/3,2*np.pi/3]),[.5,2/3,1/6])]:
  matrix=np.c_[np.ones(3),np.cos(F),[-1,1,-1]]
  c0,c1,r=np.linalg.solve(matrix,[1,1,0]);close('参考方程解'+str(F[1]),[c0,c1,r],expect)
  edge=np.array([0,np.pi/3,2*np.pi/3,np.pi]);err=c0+c1*np.cos(edge)-[1,1,0,0]
  f=np.r_[np.linspace(0,np.pi/3,10001),np.linspace(2*np.pi/3,np.pi,10001)];d=np.r_[np.ones(10001),np.zeros(10001)]
  close('带边确实覆盖全带极值'+str(F[1]),max(abs(c0+c1*np.cos(f)-d)),max(abs(err)))
  trials.append({'c0':float(c0),'c1':float(c1),'reference_r':float(r),'true_rho':float(max(abs(err))),'edges_error':err.tolist()})
 close('初次参考点遗漏峰',trials[0]['true_rho'],(4-np.sqrt(2))/8)
 close('交换后四点交替',trials[1]['edges_error'],[1/6,-1/6,1/6,-1/6])
 close('交换后实际直流',sum([1/3,.5,1/3]),7/6)
 F=np.array([0,np.pi/4,3*np.pi/4]);sol=np.linalg.solve(np.c_[np.ones(3),np.cos(F),[-1,1,-1]],[1,1,0])
 close('起步03参考解',sol,[.5,2-np.sqrt(2),1.5-np.sqrt(2)])
 close('起步03第四点',sol[0]-sol[1],-sol[2])
 # A deliberately misleading endpoint-only check: stationary point at cos(w)=0.
 P=Chebyshev([1.01,0,-.03]);close('起步04端点',[P(1),P(-1)],[.98,.98]);close('起步04导数根',P.deriv().roots(),[0]);close('起步04内部超限',P(0)-1,.04)
 for dp,ds,c,r in [(.1,.1,.5,5),(.2,.1,1/3,10/3)]:
  # Solve a two-point minimax LP; analytical interval bound independently supplied.
  M=np.array([[1/dp,-1],[-1/dp,-1],[1/ds,-1],[-1/ds,-1]])
  rhs=np.array([1/dp,-1/dp,0,0]);lp=linprog([0,1],A_ub=M,b_ub=rhs,bounds=[(None,None),(0,None)],method='highs')
  require('常数LP求解'+str(dp),lp.success);close('常数LP与手算下界'+str(dp),lp.x,[c,r])
 # Actual 35 and 37 tap designs: all stationary points + boundaries and direct DTFT.
 designs=[]
 for L in [35,37]:
  b=remez(L,[0,1000,1600,4000],[1,0],weight=[100,1000],fs=8000,grid_density=64,maxiter=100)
  m=(L-1)//2;P=Chebyshev(np.r_[b[m],2*b[m-1::-1]])
  close('抽头对称'+str(L),b,b[::-1])
  roots=P.deriv().roots();real=roots[(abs(roots.imag)<1e-9)&(roots.real>=-1)&(roots.real<=1)].real
  f=8000*np.arccos(real)/(2*np.pi);f=np.unique(np.r_[0,1000,1600,4000,f[(f<=1000)|(f>=1600)]])
  phase=2*np.pi*f/8000
  direct=np.exp(-1j*phase[:,None]*np.arange(L))@b;A=P(np.cos(phase))
  close('极值点指数求和对照'+str(L),direct*np.exp(1j*phase*m),A,1e-11)
  dp=float(max(abs(A[f<=1000]-1)));ds=float(max(abs(A[f>=1600])))
  ff=np.r_[np.linspace(0,1000,16001),np.linspace(1600,4000,16001)]
  direct_grid=np.exp(-2j*np.pi*ff[:,None]/8000*np.arange(L))@b
  real_grid=(direct_grid*np.exp(2j*np.pi*ff*m/8000)).real
  close('独立密网格复频响对照'+str(L),direct_grid*np.exp(2j*np.pi*ff*m/8000),P(np.cos(2*np.pi*ff/8000)),1e-11)
  require('密网格不超过极值枚举'+str(L),max(abs(real_grid[ff<=1000]-1))<=dp+1e-12 and max(abs(real_grid[ff>=1600]))<=ds+1e-12)
  require('候选是否合格'+str(L),(dp<=.01 and ds<=.001)==(L==37))
  designs.append({'length':L,'order':L-1,'pass_error':dp,'stop_error':ds,'rho':max(100*dp,1000*ds),'delay_ms':1000*m/8000,'coefficients':b.tolist(),'candidate_frequencies_Hz':f.tolist()})
 close('35通带数据',designs[0]['pass_error'],.01310777,5e-9);close('35阻带数据',designs[0]['stop_error'],.00131061,5e-9)
 close('37通带数据',designs[1]['pass_error'],.009772095,5e-10);close('37阻带数据',designs[1]['stop_error'],.000977523,5e-10)
 close('37群延迟毫秒',designs[1]['delay_ms'],2.25)
 # A finite grid is a relaxation of the continuous constraint. A candidate cost
 # is only an upper bound; verify primal AND dual optimality before interpreting it.
 f=np.r_[np.linspace(0,1000,2001),np.linspace(1600,4000,4001)]
 D=(f<=1000).astype(float);W=np.where(f<=1000,100.,1000.)
 basis=np.cos(2*np.pi*f[:,None]/8000*np.arange(18));aw=W[:,None]*basis
 M=np.r_[np.c_[aw,-np.ones(len(f))],np.c_[-aw,-np.ones(len(f))]];rhs=np.r_[W*D,-W*D]
 objective=np.r_[np.zeros(18),1.]
 lp=linprog(objective,A_ub=M,b_ub=rhs,bounds=[(None,None)]*18+[(0,None)],method='highs')
 require('35网格LP求解成功',lp.success)
 y=lp.ineqlin.marginals
 primal_violation=float(max(0,np.max(M@lp.x-rhs)));dual_positive=float(max(0,np.max(y)))
 stationarity=float(np.max(abs(M.T@y-objective)));gap=float(abs(rhs@y-lp.fun))
 require('35LP原始可行性',primal_violation<1e-6 and lp.x[-1]>0)
 require('35LP对偶符号',dual_positive<1e-10)
 require('35LP对偶驻定',stationarity<1e-7)
 require('35LP原始对偶目标吻合',gap<1e-6)
 require('35LP下界高于合格线',float(rhs@y)>1.30)
 close('35LP数值',lp.fun,1.3105337,1e-7)
 # Embedding shorter symmetric filter in the longer space changes only delay.
 b33=np.arange(33,dtype=float);b33=(b33+b33[::-1])/100;pad=np.pad(b33,1)
 w=np.linspace(0,np.pi,73)
 h33=np.exp(-1j*w[:,None]*np.arange(33))@b33;h35=np.exp(-1j*w[:,None]*np.arange(35))@pad
 close('33嵌入35保留实幅度',h33*np.exp(16j*w),h35*np.exp(17j*w),1e-11)
 # Rate change, type-II forced zero, and latency bound.
 b=np.array(designs[1]['coefficients']);a_old=freqz(b,worN=np.array([800]),fs=8000)[1][0];a_new=freqz(b,worN=np.array([1600]),fs=16000)[1][0]
 close('采样率翻倍对应频率',a_old,a_new);require('新1600Hz确实不合格',abs(a_new)>.99)
 close('采样率翻倍后的毫秒',18/16000*1000,1.125)
 close('过渡带归一宽度',[600/8000,600/16000],[.075,.0375])
 for b in [[.1,.4,.4,.1],[1,2,3,3,2,1]]:close('偶数对称奈奎斯特零点'+str(len(b)),np.array(b)@((-1.)**np.arange(len(b))),0)
 close('2ms最长奇数长度',2*np.floor(.002*8000)+1,33)
 # Existing exercises 25--28 use the same meanings, with changed numbers.
 close('旧25归一带边',np.array([0,2000,3000,6000])/12000,[0,1/6,1/4,1/2])
 close('旧25长度41延迟ms',20/12000*1000,5/3)
 return {'versions':{'numpy':np.__version__,'scipy':scipy.__version__},'exchange_trials':trials,'designs':designs,'LP35':{'grid_points':len(f),'primal':float(lp.fun),'dual':float(rhs@y),'primal_violation':primal_violation,'dual_sign_violation':dual_positive,'dual_stationarity_residual':stationarity,'primal_dual_gap':gap},'checks':checks,'scope':'2.12 D/E concrete examples and exercises; double precision, not interval arithmetic or student feedback','result':'PASS'}
if __name__=='__main__':
 result=run();(OUT/'FIR设计核验结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({'checks':len(checks),'designs':[{k:d[k] for k in ['length','pass_error','stop_error','delay_ms']} for d in result['designs']],'LP35':result['LP35'],'result':result['result']},ensure_ascii=False))
