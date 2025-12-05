using UnityEngine;
using WebSocketSharp;
using System.Collections.Generic;

public class LipSyncController : MonoBehaviour
{
    WebSocket ws;
    SkinnedMeshRenderer faceMesh;
    AudioSource audioSource;

    // Blender Shape Key İsimleri ve Unity BlendShape Indexleri
    public Dictionary<string, int> shapeKeyMap = new Dictionary<string, int>()
    {
        {"jaw_open", 0},
        {"mouth_wide", 1},
        {"mouth_narrow", 2},
        {"mouth_round", 3},
        {"mouth_pucker", 4}
    };

    void Start()
    {
        faceMesh = GetComponent<SkinnedMeshRenderer>();
        audioSource = gameObject.AddComponent<AudioSource>();

        // Mikrofonu başlat
        audioSource.clip = Microphone.Start(null, true, 1, 44100);
        audioSource.loop = true;
        audioSource.Play();

        // WebSocket bağlantısı
        ws = new WebSocket("ws://localhost:8080");
        ws.OnMessage += (sender, e) => ProcessServerData(e.Data);
        ws.Connect();
    }

    void Update()
    {
        // Ses seviyesini hesapla ve sunucuya gönder
        if (ws.IsAlive)
        {
            float volume = GetRMSVolume();
            ws.Send(volume.ToString("F4"));
        }
    }

    float GetRMSVolume()
    {
        float[] samples = new float[1024];
        audioSource.GetOutputData(samples, 0);
        float sum = 0;
        foreach (var sample in samples) sum += sample * sample;
        return Mathf.Sqrt(sum / samples.Length) * 10f; // Amplifikasyon
    }

    void ProcessServerData(string json)
    {
        var data = JsonUtility.FromJson<ServerData>(json);

        foreach (var shape in data.shapes)
        {
            if (shapeKeyMap.TryGetValue(shape.Key, out int index))
            {
                faceMesh.SetBlendShapeWeight(index, shape.Value * 100f);
            }
        }
    }

    void OnDestroy()
    {
        if (ws != null) ws.Close();
        Microphone.End(null);
    }

    [System.Serializable]
    public class ServerData
    {
        public string phoneme;
        public Dictionary<string, float> shapes;
        public float volume;
    }
}