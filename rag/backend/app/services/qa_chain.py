import os
from langchain.chat_models import init_chat_model
from langchain_classic.chains import RetrievalQA
from langchain_core.callbacks.streaming_stdout import StreamingStdOutCallbackHandler
from app.services.vector_store import vector_store
from app.core.config import settings

class QAService:
    def __init__(self):
        if settings.HUGGINGFACEHUB_API_TOKEN:
            os.environ["HUGGINGFACEHUB_API_TOKEN"] = settings.HUGGINGFACEHUB_API_TOKEN
            
        self.llm = init_chat_model(
            "microsoft/Phi-3-mini-4k-instruct",
            model_provider="huggingface",
            temperature=0.7,
            max_tokens=1024,
        )
    
    def get_answer(self, question: str):
        retriever = vector_store.as_retriever()
        if not retriever:
            return {"answer": "No documents indexed.", "sources": []}

        # Create chain
        qa_chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            chain_type="stuff",
            retriever=retriever,
            return_source_documents=True
        )
        
        result = qa_chain.invoke({"query": question})
        
        answer = result.get("result", "")
        source_docs = result.get("source_documents", [])
        sources = [doc.metadata.get("title", "Unknown") for doc in source_docs]
        
        # Deduplicate sources
        sources = list(set(sources))
        
        return {"answer": answer, "sources": sources}

    async def get_answer_stream(self, question: str):
        """
        Generator for streaming response.
        Uses astream from LangChain Runnable.
        """
        retriever = vector_store.as_retriever()
        if not retriever:
            yield "No documents indexed."
            return

        from langchain_core.prompts import ChatPromptTemplate
        from langchain.schema.runnable import RunnablePassthrough
        from langchain.schema.output_parser import StrOutputParser

        template = """Answer the question based only on the following context:
{context}

Question: {question}
"""
        prompt = ChatPromptTemplate.from_template(template)
        
        def format_docs(docs):
            return "\n\n".join([d.page_content for d in docs])

        rag_chain = (
            {"context": retriever | format_docs, "question": RunnablePassthrough()}
            | prompt
            | self.llm
            | StrOutputParser()
        )

        async for chunk in rag_chain.astream(question):
            yield chunk

qa_service = QAService()
