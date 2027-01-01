Shader "Cloudbell/Sky"
{
    SubShader
    {
        Tags { "Queue"="Background" "RenderType"="Background" "PreviewType"="Skybox" }
        Cull Off ZWrite Off
        Pass
        {
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Color.hlsl"
            float _CloudRegion;
            float _CloudTime;
            struct Varying { float4 vertex : SV_POSITION; float3 ray : TEXCOORD0; };
            Varying vert(float4 pos : POSITION)
            {
                Varying o;
                o.vertex = TransformObjectToHClip(pos.xyz);
                o.ray = pos.xyz;
                return o;
            }
            half4 frag(Varying i) : SV_Target
            {
                float3 d = normalize(i.ray);
                float3 horizon = float3(1,.95,.84), zenith = float3(.14,.55,.87);
                if (_CloudRegion==1) { horizon=float3(.63,1,.94); zenith=float3(.02,.46,.8); }
                if (_CloudRegion==2) { horizon=float3(1,.7,.46); zenith=float3(.56,.36,.69); }
                if (_CloudRegion==3) { horizon=float3(.87,.94,1); zenith=float3(.21,.49,.76); }
                if (_CloudRegion==4) { horizon=float3(.57,.4,.74); zenith=float3(.07,.08,.22); }
                float3 color = lerp(horizon,zenith,pow(saturate(d.y*1.4),.52));
                float dist=length(d-normalize(float3(-.48,.34,1)));
                float3 sun=_CloudRegion==4 ? float3(.8,1,1) : float3(1,.96,.81);
                color=lerp(color+sun*.36*exp(-6*dist),sun,1-smoothstep(.055,.058,dist));
                if (_CloudRegion==4)
                {
                    float band=.35+.14*sin(d.x*6+_CloudTime*.18)-.11*d.z;
                    color+=float3(.02,.6,.48)*exp(-abs(d.y-band)*14)*(.6+.4*sin(d.x*61+_CloudTime));
                }
                #ifndef UNITY_COLORSPACE_GAMMA
                color = SRGBToLinear(color);
                #endif
                return half4(color,1);
            }
            ENDHLSL
        }
    }
}
