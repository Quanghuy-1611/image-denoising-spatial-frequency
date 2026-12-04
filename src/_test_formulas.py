import sys
sys.path.insert(0, "src")
from docx_helpers import latex_to_oMath
tests = {
 "gray": r"I(x,y)=0.299\,R(x,y)+0.587\,G(x,y)+0.114\,B(x,y)",
 "conv": r"g(x,y)=\sum_{s=-a}^{a}\sum_{t=-b}^{b} w(s,t)\,f(x-s,\,y-t)",
 "grad": r"\nabla f=\begin{bmatrix} G_x \\ G_y \end{bmatrix}=\begin{bmatrix} \partial f/\partial x \\ \partial f/\partial y \end{bmatrix}",
 "sobel": r"K_x=\begin{bmatrix} -1 & 0 & 1 \\ -2 & 0 & 2 \\ -1 & 0 & 1 \end{bmatrix}",
 "mag": r"G=\sqrt{G_x^2+G_y^2},\qquad \theta=\arctan\left(\frac{G_y}{G_x}\right)",
 "dft": r"F(u,v)=\sum_{x=0}^{M-1}\sum_{y=0}^{N-1} f(x,y)\,e^{-j2\pi\left(\frac{ux}{M}+\frac{vy}{N}\right)}",
 "conv_thm": r"f(x,y)*h(x,y)\;\Longleftrightarrow\;F(u,v)\,H(u,v)",
 "ghpf": r"H_{G}(u,v)=1-\exp\left(-\frac{D^2(u,v)}{2D_0^2}\right)",
 "bw": r"H_{B}(u,v)=\frac{1}{1+\left[D_0/D(u,v)\right]^{2n}}",
 "ideal": r"H_{I}(u,v)=\begin{cases} 0 & D(u,v)\le D_0 \\ 1 & D(u,v)>D_0 \end{cases}",
 "otsu": r"\sigma_B^2(t)=\omega_0(t)\,\omega_1(t)\,\left[\mu_0(t)-\mu_1(t)\right]^2",
 "argmax": r"T^{*}=\underset{0\le t<L}{\arg\max}\;\sigma_B^2(t)",
 "dice": r"\mathrm{Dice}=\frac{2\,|E_{a}\cap E_{b}|}{|E_{a}|+|E_{b}|}",
 "bil": r"I_{f}(p)=\frac{1}{W_p}\sum_{q\in\Omega} I(q)\,\exp\left(-\frac{\|p-q\|^2}{2\sigma_s^2}\right)\exp\left(-\frac{(I(p)-I(q))^2}{2\sigma_r^2}\right)",
 "inline": r"D_0",
 "sinc": r"h(x)=\frac{\sin(2\pi f_c x)}{\pi x}",
 "bigO": r"\mathcal{O}(MN\log(MN))",
 "pr": r"P=\frac{TP}{TP+FP},\quad R=\frac{TP}{TP+FN},\quad F_1=\frac{2PR}{P+R}",
}
for k, v in tests.items():
    try:
        om = latex_to_oMath(v)
        print("OK ", k, len(om))
    except Exception as e:
        print("ERR", k, type(e).__name__, e)
