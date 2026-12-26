//! Saved games: camouflage and window covers.
//! Values have to be read in the order in which they were written, all of them: the game's format has no names
class Andx_FennekCamouflageComponentSerializer : ScriptedComponentSerializer
{
	//------------------------------------------------------------------------------------------------
	override static typename GetTargetType()
	{
		return Andx_FennekCamouflageComponent;
	}

	//------------------------------------------------------------------------------------------------
	override protected ESerializeResult Serialize(notnull IEntity owner, notnull GenericComponent component, notnull SaveContext context)
	{
		return Write(Andx_FennekCamouflageComponent.Cast(component), context);
	}

	//------------------------------------------------------------------------------------------------
	override protected bool Deserialize(notnull IEntity owner, notnull GenericComponent component, notnull LoadContext context)
	{
		return Read(Andx_FennekCamouflageComponent.Cast(component), context);
	}

	//------------------------------------------------------------------------------------------------
	static ESerializeResult Write(notnull Andx_FennekCamouflageComponent camouflage, notnull SaveContext context)
	{
		int kind = camouflage.GetKind();
		bool covers = camouflage.AreWindowCoversAttached();
		context.WriteValue("version", 1);
		context.WriteValue("kind", kind);
		context.WriteValue("windowCovers", covers);
		return ESerializeResult.OK;
	}

	//------------------------------------------------------------------------------------------------
	static bool Read(notnull Andx_FennekCamouflageComponent camouflage, notnull LoadContext context)
	{
		int version;
		context.ReadValue("version", version);
		int kind;
		if (context.ReadValue("kind", kind))
			camouflage.SetKind(kind);

		bool covers;
		if (context.ReadValue("windowCovers", covers))
			camouflage.SetWindowCovers(covers);

		return true;
	}
}

//! Saved games: ground sensors outside and their reports
class Andx_FennekGroundSensorStoreComponentSerializer : ScriptedComponentSerializer
{
	//------------------------------------------------------------------------------------------------
	override static typename GetTargetType()
	{
		return Andx_FennekGroundSensorStoreComponent;
	}

	//------------------------------------------------------------------------------------------------
	override protected ESerializeResult Serialize(notnull IEntity owner, notnull GenericComponent component, notnull SaveContext context)
	{
		return Write(Andx_FennekGroundSensorStoreComponent.Cast(component), context);
	}

	//------------------------------------------------------------------------------------------------
	override protected bool Deserialize(notnull IEntity owner, notnull GenericComponent component, notnull LoadContext context)
	{
		return Read(Andx_FennekGroundSensorStoreComponent.Cast(component), context);
	}

	//------------------------------------------------------------------------------------------------
	static ESerializeResult Write(notnull Andx_FennekGroundSensorStoreComponent store, notnull SaveContext context)
	{
		array<ref Andx_FennekSavedStation> stations = {};
		store.GetStationsOutside(stations);
		string reports = store.GetReports();
		if (stations.IsEmpty() && reports.IsEmpty())
			return ESerializeResult.DEFAULT;

		context.WriteValue("version", 1);
		context.WriteValue("reports", reports);
		bool previous = context.EnableTypeDiscriminator(false);
		context.WriteValue("stations", stations);
		context.EnableTypeDiscriminator(previous);
		return ESerializeResult.OK;
	}

	//------------------------------------------------------------------------------------------------
	static bool Read(notnull Andx_FennekGroundSensorStoreComponent store, notnull LoadContext context)
	{
		int version;
		context.ReadValue("version", version);
		string reports;
		context.ReadValue("reports", reports);
		array<ref Andx_FennekSavedStation> stations = {};
		bool previous = context.EnableTypeDiscriminator(false);
		context.ReadValue("stations", stations);
		context.EnableTypeDiscriminator(previous);
		store.Restore(stations, reports);
		return true;
	}
}

//! Saved games: tape on the number plates
class Andx_FennekMarkingsComponentSerializer : ScriptedComponentSerializer
{
	//------------------------------------------------------------------------------------------------
	override static typename GetTargetType()
	{
		return Andx_FennekMarkingsComponent;
	}

	//------------------------------------------------------------------------------------------------
	override protected ESerializeResult Serialize(notnull IEntity owner, notnull GenericComponent component, notnull SaveContext context)
	{
		bool taped = Andx_FennekMarkingsComponent.Cast(component).IsPlateTaped();
		context.WriteValue("version", 1);
		context.WriteValue("plateTaped", taped);
		return ESerializeResult.OK;
	}

	//------------------------------------------------------------------------------------------------
	override protected bool Deserialize(notnull IEntity owner, notnull GenericComponent component, notnull LoadContext context)
	{
		int version;
		context.ReadValue("version", version);
		bool taped;
		if (context.ReadValue("plateTaped", taped))
			Andx_FennekMarkingsComponent.Cast(component).SetPlateTaped(taped);

		return true;
	}
}
