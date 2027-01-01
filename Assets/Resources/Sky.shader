Shader "Cloudbell/Sky"
{
    Properties { _CloudSea ("Painted cloud layer", 2D) = "white" {} }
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
            TEXTURE2D(_CloudSea);
            SAMPLER(sampler_CloudSea);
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
                float u=atan2(d.x,d.z)*.63662+.39+_CloudTime*.0017;
                float2 uv=float2(1-abs(frac(u*.5)*2-1),.48+d.y*(d.y<0 ? .48 : .78));
                float3 paint=SAMPLE_TEXTURE2D(_CloudSea,sampler_CloudSea,saturate(uv)).rgb;
                #ifndef UNITY_COLORSPACE_GAMMA
                paint=LinearToSRGB(paint);
                #endif
                if (_CloudRegion==1) paint*=float3(.77,1,1.03);
                if (_CloudRegion==2) paint=lerp(paint*float3(1.14,.7,.72),color,.42);
                if (_CloudRegion==3) paint=lerp(paint*float3(.88,1,1.1),float3(.79,.92,1),.2);
                if (_CloudRegion==4) paint*=float3(.48,.38,.69);
                float edge=smoothstep(-1.,-.91,d.y)*(1-smoothstep(.3,.75,d.y));
                color=lerp(color,paint,edge*.92);
                float dist=length(d-normalize(float3(-.48,.34,1)));
                float3 sun=_CloudRegion==4 ? float3(.8,1,1) : float3(1,.96,.81);
                color=lerp(color+sun*.51*exp(-6*dist),sun,1-smoothstep(.051,.054,dist));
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
