import keras
from keras import layers
from preprocess import load_and_preprocess, FEATURE_NAMES, CLASSES

def build_explainable_nids_transformer(num_features=6, num_classes=4, d_model=32, num_heads=4):
    inputs = keras.Input(shape=(num_features,), name="flow_features")

    x = layers.Reshape((num_features, 1))(inputs)
    x = layers.Dense(d_model)(x)

    positions = keras.ops.arange(start=0, stop=num_features, step=1)
    pos_embedding = layers.Embedding(input_dim=num_features, output_dim=d_model)(positions)
    x = x + pos_embedding

    attn_layer = layers.MultiHeadAttention(num_heads=num_heads, key_dim=d_model // num_heads)
    attn_output, attn_scores = attn_layer(query=x, value=x, key=x, return_attention_scores=True)

    x = layers.LayerNormalization(epsilon=1e-6)(x + attn_output)

    ffn = keras.Sequential([
        layers.Dense(d_model * 2, activation="relu"),
        layers.Dense(d_model),
    ])
    x = layers.LayerNormalization(epsilon=1e-6)(x + ffn(x))

    pooled = layers.GlobalAveragePooling1D()(x)
    outputs = layers.Dense(num_classes, activation="softmax", name="prediction")(pooled)

    return keras.Model(inputs=inputs, outputs=[outputs, attn_scores], name="AegisFlow_Transformer")

if __name__ == "__main__":
    X_train, y_train = load_and_preprocess()
    model = build_explainable_nids_transformer(len(FEATURE_NAMES), len(CLASSES))

    train_model = keras.Model(inputs=model.input, outputs=model.output[0])
    train_model.compile(optimizer="adam", loss="sparse_categorical_crossentropy", metrics=["accuracy"])
    train_model.fit(X_train, y_train, epochs=10, batch_size=64, validation_split=0.15, verbose=1)

    model.save("nids_transformer.keras")
    print("Saved nids_transformer.keras successfully.")
